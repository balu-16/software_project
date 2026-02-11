import { motion } from 'framer-motion';
import { AlertTriangle, Brain, Search, Lightbulb, FileCode2 } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import type { CodeIssue } from '@/stores/analysisStore';
import {
  AccordionItem,
  AccordionTrigger,
  AccordionContent,
} from '@/components/ui/accordion';

interface IssueCardProps {
  issue: CodeIssue;
  index: number;
}

const severityConfig = {
  HIGH: { class: 'severity-high', icon: AlertTriangle, accent: 'border-l-destructive' },
  MEDIUM: { class: 'severity-medium', icon: AlertTriangle, accent: 'border-l-warning' },
  LOW: { class: 'severity-low', icon: AlertTriangle, accent: 'border-l-info' },
};

export function IssueCard({ issue, index }: IssueCardProps) {
  const config = severityConfig[issue.severity];
  const Icon = config.icon;

  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.3, delay: index * 0.04 }}
    >
      <AccordionItem
        value={issue.id}
        className={`glass rounded-xl mb-3 border-border/40 overflow-hidden border-l-[3px] ${config.accent} hover:shadow-md transition-shadow duration-200`}
      >
        <AccordionTrigger className="px-5 py-4 hover:no-underline hover:bg-secondary/30">
          <div className="flex items-start gap-3.5 text-left w-full pr-4">
            <div className={`w-8 h-8 rounded-lg ${config.class} flex items-center justify-center shrink-0 mt-0.5`}>
              <Icon className="w-3.5 h-3.5" />
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1.5 flex-wrap">
                <Badge variant="outline" className={`${config.class} text-[10px] font-bold font-mono border px-2 py-0.5 uppercase tracking-wider`}>
                  {issue.severity}
                </Badge>
                <Badge variant="outline" className="text-[10px] border-border/50 text-muted-foreground px-2 py-0.5">
                  {issue.source === 'AI Semantic' ? (
                    <><Brain className="w-2.5 h-2.5 mr-1" /> AI Semantic</>
                  ) : (
                    <><Search className="w-2.5 h-2.5 mr-1" /> Static Analysis</>
                  )}
                </Badge>
              </div>
              <p className="font-semibold text-foreground text-sm leading-snug">{issue.title}</p>
              <p className="text-xs text-muted-foreground font-mono mt-1.5 flex items-center gap-1.5">
                <FileCode2 className="w-3 h-3" />
                {issue.file}:{issue.line}
              </p>
            </div>
          </div>
        </AccordionTrigger>
        <AccordionContent className="px-5 pb-5">
          <div className="ml-[3rem]">
            <p className="text-sm text-secondary-foreground mb-4 leading-relaxed">
              {issue.description}
            </p>
            {issue.suggestion && (
              <div className="rounded-xl bg-primary/[0.04] border border-primary/10 p-4 overflow-x-auto">
                <p className="text-xs text-primary font-semibold mb-2 flex items-center gap-1.5">
                  <Lightbulb className="w-3.5 h-3.5" />
                  Suggested Fix
                </p>
                <pre className="text-sm font-mono text-foreground whitespace-pre-wrap leading-relaxed">
                  {issue.suggestion}
                </pre>
              </div>
            )}
          </div>
        </AccordionContent>
      </AccordionItem>
    </motion.div>
  );
}
