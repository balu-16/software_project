import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Brain, ArrowLeft, AlertTriangle, Info, LogOut, Shield, FileCode2, BarChart3, Sparkles } from 'lucide-react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { useAnalysisStore } from '@/stores/analysisStore';
import { useAuthStore } from '@/stores/authStore';
import { UploadZone } from '@/components/UploadZone';
import { ProcessingTerminal } from '@/components/ProcessingTerminal';
import { HealthGauge } from '@/components/HealthGauge';
import { IssueCard } from '@/components/IssueCard';
import { FileExplorer } from '@/components/FileExplorer';
import { ThemeToggle } from '@/components/ThemeToggle';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Accordion } from '@/components/ui/accordion';

const pageVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, y: -20 },
};

export default function Dashboard() {
  const [searchParams] = useSearchParams();
  const { state, report, reset, startMockAnalysis, errorMessage } = useAnalysisStore();
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();
  const [selectedFile, setSelectedFile] = useState<string | null>(null);

  const handleLogout = () => {
    logout();
    reset();
    navigate('/');
  };

  useEffect(() => {
    if (searchParams.get('demo') === 'true' && state === 'idle') {
      startMockAnalysis('demo-project.zip');
    }
  }, [searchParams, state, startMockAnalysis]);

  const filteredIssues = report?.issues.filter(
    (i) => !selectedFile || i.file === selectedFile
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-background to-secondary/30">
      {/* Header */}
      <header className="border-b border-border/50 glass-strong sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/">
              <Button variant="ghost" size="icon" className="text-muted-foreground hover:text-foreground">
                <ArrowLeft className="w-4 h-4" />
              </Button>
            </Link>
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary/20 to-primary/5 flex items-center justify-center border border-primary/20">
                <Brain className="w-4 h-4 text-primary" />
              </div>
              <span className="font-bold text-lg text-foreground tracking-tight">
                CodeLens<span className="text-primary">AI</span>
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {state === 'complete' && (
              <Button
                variant="outline"
                size="sm"
                onClick={reset}
                className="border-border/50 text-muted-foreground hover:text-foreground hover:bg-secondary/80 gap-1.5"
              >
                <Sparkles className="w-3.5 h-3.5" />
                New Analysis
              </Button>
            )}
            <ThemeToggle />
            <div className="hidden sm:flex items-center gap-2 ml-1 px-3 py-1.5 rounded-lg bg-secondary/50 border border-border/30">
              <div className="w-6 h-6 rounded-full bg-gradient-to-br from-primary/40 to-primary/10 flex items-center justify-center text-xs font-bold text-primary">
                {user?.name?.charAt(0)?.toUpperCase() || 'U'}
              </div>
              <span className="text-sm text-muted-foreground font-medium">
                {user?.name}
              </span>
            </div>
            <Button
              variant="ghost"
              size="icon"
              onClick={handleLogout}
              className="text-muted-foreground hover:text-destructive"
            >
              <LogOut className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </header>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        <AnimatePresence mode="wait">
          {/* IDLE: Upload */}
          {(state === 'idle' || state === 'uploading') && (
            <motion.div
              key="upload"
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
              transition={{ duration: 0.4 }}
              className="flex flex-col items-center justify-center min-h-[60vh]"
            >
              <motion.div
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: 0.1 }}
                className="text-center"
              >
                <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-primary/10 border border-primary/20 text-primary text-sm font-medium mb-6">
                  <Sparkles className="w-3.5 h-3.5" />
                  AI-Powered Analysis
                </div>
                <h2 className="text-3xl font-bold text-foreground mb-3">Start Code Review</h2>
                <p className="text-muted-foreground mb-8 max-w-md mx-auto">
                  Upload a ZIP archive of your project and let AI analyze your code for issues, vulnerabilities, and improvements
                </p>
              </motion.div>
              <UploadZone />
            </motion.div>
          )}

          {/* PROCESSING */}
          {state === 'processing' && (
            <motion.div
              key="processing"
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
              transition={{ duration: 0.4 }}
              className="flex flex-col items-center justify-center min-h-[60vh]"
            >
              <ProcessingTerminal />
            </motion.div>
          )}

          {/* ERROR */}
          {state === 'error' && (
            <motion.div
              key="error"
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
              transition={{ duration: 0.4 }}
              className="flex flex-col items-center justify-center min-h-[60vh]"
            >
              <div className="glass rounded-2xl p-10 max-w-md text-center border-destructive/20">
                <div className="w-16 h-16 rounded-2xl bg-destructive/10 flex items-center justify-center mx-auto mb-5">
                  <AlertTriangle className="w-8 h-8 text-destructive" />
                </div>
                <h2 className="text-xl font-bold text-foreground mb-2">Analysis Failed</h2>
                <p className="text-muted-foreground mb-6 leading-relaxed">
                  {errorMessage || 'An unexpected error occurred during analysis.'}
                </p>
                <Button onClick={reset} variant="outline" className="gap-2">
                  <Sparkles className="w-3.5 h-3.5" />
                  Try Again
                </Button>
              </div>
            </motion.div>
          )}

          {/* REPORT */}
          {state === 'complete' && report && (
            <motion.div
              key="report"
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
              transition={{ duration: 0.4 }}
            >
              {/* Report Header — gradient hero card */}
              <div className="relative glass rounded-2xl p-8 mb-6 overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-blue-500/5 pointer-events-none" />
                <div className="relative flex flex-col md:flex-row items-center gap-8">
                  <HealthGauge score={report.healthScore} />
                  <div className="flex-1 text-center md:text-left">
                    <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-success/10 border border-success/20 text-success text-xs font-medium mb-3">
                      <Shield className="w-3 h-3" />
                      Analysis Complete
                    </div>
                    <h2 className="text-2xl font-bold text-foreground mb-1">Code Review Report</h2>
                    <p className="text-muted-foreground mb-6">
                      Found <span className="font-semibold text-foreground">{report.totalIssues}</span> issues across <span className="font-semibold text-foreground">{report.files.length}</span> files
                    </p>

                    {/* Stat cards row */}
                    <div className="grid grid-cols-3 gap-3">
                      <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2 }}
                        className="stat-card bg-destructive/5 border-destructive/20"
                      >
                        <div className="flex items-center gap-2 mb-1.5">
                          <div className="w-6 h-6 rounded-md bg-destructive/10 flex items-center justify-center">
                            <AlertTriangle className="w-3 h-3 text-destructive" />
                          </div>
                          <span className="text-xs text-muted-foreground font-medium">High</span>
                        </div>
                        <p className="text-2xl font-bold text-destructive">{report.highCount}</p>
                      </motion.div>
                      <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.3 }}
                        className="stat-card bg-warning/5 border-warning/20"
                      >
                        <div className="flex items-center gap-2 mb-1.5">
                          <div className="w-6 h-6 rounded-md bg-warning/10 flex items-center justify-center">
                            <AlertTriangle className="w-3 h-3 text-warning" />
                          </div>
                          <span className="text-xs text-muted-foreground font-medium">Medium</span>
                        </div>
                        <p className="text-2xl font-bold text-warning">{report.mediumCount}</p>
                      </motion.div>
                      <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.4 }}
                        className="stat-card bg-info/5 border-info/20"
                      >
                        <div className="flex items-center gap-2 mb-1.5">
                          <div className="w-6 h-6 rounded-md bg-info/10 flex items-center justify-center">
                            <Info className="w-3 h-3 text-info" />
                          </div>
                          <span className="text-xs text-muted-foreground font-medium">Low</span>
                        </div>
                        <p className="text-2xl font-bold text-info">{report.lowCount}</p>
                      </motion.div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Split View */}
              <div className="grid md:grid-cols-[280px_1fr] gap-6">
                {/* File Explorer */}
                <div className="glass rounded-2xl p-4 h-fit sticky top-20">
                  <FileExplorer
                    report={report}
                    selectedFile={selectedFile}
                    onSelectFile={setSelectedFile}
                  />
                  {selectedFile && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => setSelectedFile(null)}
                      className="w-full mt-3 text-xs text-muted-foreground hover:text-primary"
                    >
                      Show all issues
                    </Button>
                  )}
                </div>

                {/* Issues */}
                <div>
                  <div className="flex items-center justify-between mb-4 px-1">
                    <h3 className="font-semibold text-foreground flex items-center gap-2">
                      <BarChart3 className="w-4 h-4 text-primary" />
                      {selectedFile ? (
                        <span className="font-mono text-sm">{selectedFile}</span>
                      ) : (
                        'All Issues'
                      )}
                    </h3>
                    <Badge variant="outline" className="text-xs border-border/50 text-muted-foreground font-mono">
                      {filteredIssues?.length} issue{filteredIssues?.length !== 1 ? 's' : ''}
                    </Badge>
                  </div>
                  <Accordion type="multiple">
                    {filteredIssues?.map((issue, i) => (
                      <IssueCard key={issue.id} issue={issue} index={i} />
                    ))}
                  </Accordion>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
