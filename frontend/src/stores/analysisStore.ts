import { create } from 'zustand';

export interface CodeIssue {
  id: string;
  file: string;
  line: number;
  severity: 'HIGH' | 'MEDIUM' | 'LOW';
  source: 'AI Semantic' | 'Static Analysis';
  title: string;
  description: string;
  suggestion?: string;
}

export interface AnalysisReport {
  healthScore: number;
  totalIssues: number;
  highCount: number;
  mediumCount: number;
  lowCount: number;
  files: string[];
  issues: CodeIssue[];
}

export type AnalysisState = 'idle' | 'uploading' | 'processing' | 'complete' | 'error';

interface AnalysisStore {
  state: AnalysisState;
  report: AnalysisReport | null;
  fileName: string | null;
  processingStep: number;
  errorMessage: string | null;
  setState: (state: AnalysisState) => void;
  setReport: (report: AnalysisReport) => void;
  setFileName: (name: string) => void;
  setProcessingStep: (step: number) => void;
  reset: () => void;
  startAnalysis: (file: File) => void;
  startMockAnalysis: (fileName: string) => void;
}

const PROCESSING_STEPS = [
  '> Receiving ZIP archive...',
  '> Validating file integrity...',
  '> Extracting project files...',
  '> Scanning directory structure...',
  '> Running Pylint analysis...',
  '> Running ESLint analysis...',
  '> Detecting language patterns...',
  '> Initializing Llama 3.3 reasoning engine...',
  '> Performing semantic code review...',
  '> Cross-referencing static & AI findings...',
  '> Calculating Health Score...',
  '> Generating report...',
  '> Analysis complete ✓',
];

export { PROCESSING_STEPS };

const STATUS_TO_STEP: Record<string, number> = {
  'Job queued': 0,
  'Processing started': 1,
  'Extracting archive': 2,
  'Scanning files': 3,
  'Running static analysis': 4,
  'Running AI review': 7,
  'Generating report': 10,
  'Analysis complete': 12,
};

function mapStatusToStep(message: string): number {
  for (const [key, step] of Object.entries(STATUS_TO_STEP)) {
    if (message.toLowerCase().includes(key.toLowerCase())) {
      return step;
    }
  }
  return 0;
}

interface BackendIssue {
  severity: string;
  category: string;
  line: number;
  description: string;
  suggested_fix: string;
  confidence: number;
  source: string;
  file?: string;
}

interface BackendReport {
  summary: {
    total_files_analyzed: number;
    total_issues: number;
    project_score: number;
  };
  issues: BackendIssue[];
  analysis_time_seconds: number;
}

function transformReport(backend: BackendReport): AnalysisReport {
  const issues: CodeIssue[] = backend.issues.map((issue, idx) => {
    const isAI = issue.source === 'ai';
    const desc = issue.description || '';
    const bracketMatch = desc.match(/^\[.*?\]\s*/);
    const title = bracketMatch
      ? desc.slice(bracketMatch[0].length).slice(0, 80)
      : desc.slice(0, 80);

    return {
      id: String(idx + 1),
      file: issue.file || 'unknown',
      line: issue.line || 0,
      severity: (['HIGH', 'MEDIUM', 'LOW'].includes(issue.severity?.toUpperCase())
        ? issue.severity.toUpperCase()
        : 'LOW') as 'HIGH' | 'MEDIUM' | 'LOW',
      source: isAI ? 'AI Semantic' : 'Static Analysis',
      title: title || 'Code Issue',
      description: desc,
      suggestion: issue.suggested_fix || undefined,
    };
  });

  const files = [...new Set(issues.map((i) => i.file))];
  const highCount = issues.filter((i) => i.severity === 'HIGH').length;
  const mediumCount = issues.filter((i) => i.severity === 'MEDIUM').length;
  const lowCount = issues.filter((i) => i.severity === 'LOW').length;

  return {
    healthScore: Math.round(backend.summary.project_score),
    totalIssues: backend.summary.total_issues,
    highCount,
    mediumCount,
    lowCount,
    files,
    issues,
  };
}

export const useAnalysisStore = create<AnalysisStore>((set, get) => ({
  state: 'idle',
  report: null,
  fileName: null,
  processingStep: 0,
  errorMessage: null,
  setState: (state) => set({ state }),
  setReport: (report) => set({ report }),
  setFileName: (name) => set({ fileName: name }),
  setProcessingStep: (step) => set({ processingStep: step }),
  reset: () => set({ state: 'idle', report: null, fileName: null, processingStep: 0, errorMessage: null }),

  startAnalysis: async (file: File) => {
    set({ state: 'uploading', fileName: file.name, processingStep: 0, errorMessage: null });

    try {
      const formData = new FormData();
      formData.append('file', file);

      const uploadRes = await fetch('/api/analyze', {
        method: 'POST',
        body: formData,
      });

      if (!uploadRes.ok) {
        const err = await uploadRes.json().catch(() => ({ detail: 'Upload failed' }));
        throw new Error(err.detail || `Upload failed (${uploadRes.status})`);
      }

      const uploadData = await uploadRes.json();
      const jobId: string = uploadData.job_id;

      set({ state: 'processing', processingStep: 1 });

      // Poll for status
      const pollInterval = 1500;
      const maxPolls = 200; // ~5 min max
      let polls = 0;

      const poll = async () => {
        while (polls < maxPolls) {
          polls++;
          await new Promise((r) => setTimeout(r, pollInterval));

          const statusRes = await fetch(`/api/status/${jobId}`);
          if (!statusRes.ok) {
            continue;
          }

          const statusData = await statusRes.json();
          const status = statusData.status;
          const message = statusData.message || '';

          // Update processing step based on backend message
          const step = mapStatusToStep(message);
          if (step > get().processingStep) {
            set({ processingStep: step });
          }

          if (status === 'completed') {
            set({ processingStep: PROCESSING_STEPS.length - 1 });

            if (statusData.report) {
              const report = transformReport(statusData.report as BackendReport);
              // Small delay so the user sees "Analysis complete ✓"
              await new Promise((r) => setTimeout(r, 600));
              set({ state: 'complete', report });
            } else {
              set({ state: 'complete', report: {
                healthScore: 100,
                totalIssues: 0,
                highCount: 0,
                mediumCount: 0,
                lowCount: 0,
                files: [],
                issues: [],
              }});
            }
            return;
          }

          if (status === 'failed') {
            throw new Error(message || 'Analysis failed on the server');
          }
        }
        throw new Error('Analysis timed out. Please try again.');
      };

      await poll();

    } catch (err: any) {
      console.error('Analysis error:', err);
      set({
        state: 'error',
        errorMessage: err.message || 'An unexpected error occurred',
      });
      // Fallback to idle after showing error briefly
      setTimeout(() => {
        if (get().state === 'error') {
          set({ state: 'idle', errorMessage: null });
        }
      }, 5000);
    }
  },

  startMockAnalysis: (fileName: string) => {
    // Keep mock for demo mode — triggers real analysis with a fake delay then redirects
    set({ state: 'uploading', fileName });
    setTimeout(() => {
      set({ state: 'processing', processingStep: 0 });
      let step = 0;
      const interval = setInterval(() => {
        step++;
        if (step >= PROCESSING_STEPS.length) {
          clearInterval(interval);
          set({
            state: 'complete',
            report: {
              healthScore: 72,
              totalIssues: 0,
              highCount: 0,
              mediumCount: 0,
              lowCount: 0,
              files: [],
              issues: [],
            },
          });
        } else {
          set({ processingStep: step });
        }
      }, 800);
    }, 1000);
  },
}));
