import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Terminal } from 'lucide-react';
import { useAnalysisStore, PROCESSING_STEPS } from '@/stores/analysisStore';

export function ProcessingTerminal() {
  const processingStep = useAnalysisStore((s) => s.processingStep);
  const fileName = useAnalysisStore((s) => s.fileName);
  const [visibleLines, setVisibleLines] = useState<string[]>([]);

  useEffect(() => {
    setVisibleLines(PROCESSING_STEPS.slice(0, processingStep + 1));
  }, [processingStep]);

  const progress = ((processingStep + 1) / PROCESSING_STEPS.length) * 100;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="w-full max-w-2xl mx-auto"
    >
      <div className="glass-strong rounded-2xl overflow-hidden">
        {/* Title bar */}
        <div className="flex items-center gap-3 px-5 py-3 border-b border-border/30">
          <div className="flex gap-1.5">
            <div className="w-3 h-3 rounded-full bg-destructive/60" />
            <div className="w-3 h-3 rounded-full bg-warning/60" />
            <div className="w-3 h-3 rounded-full bg-success/60" />
          </div>
          <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono">
            <Terminal className="w-3.5 h-3.5" />
            <span>codelens — analyzing {fileName}</span>
          </div>
        </div>

        {/* Terminal content */}
        <div className="p-5 min-h-[300px] font-mono text-sm space-y-1">
          {visibleLines.map((line, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.2 }}
              className={`${
                i === visibleLines.length - 1
                  ? 'text-primary'
                  : 'text-muted-foreground'
              }`}
            >
              {line}
              {i === visibleLines.length - 1 && (
                <span className="inline-block w-2 h-4 ml-1 bg-primary animate-typing-cursor border-r-2" />
              )}
            </motion.div>
          ))}
        </div>

        {/* Progress bar */}
        <div className="px-5 pb-5">
          <div className="h-1.5 bg-muted rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-gradient-to-r from-primary to-cyan-300 rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${progress}%` }}
              transition={{ duration: 0.5 }}
              style={{ boxShadow: '0 0 20px hsl(175 80% 50% / 0.4)' }}
            />
          </div>
          <p className="text-xs text-muted-foreground mt-2 text-right">
            {Math.round(progress)}% complete
          </p>
        </div>
      </div>
    </motion.div>
  );
}
