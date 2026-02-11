import { motion } from 'framer-motion';
import { FileText, Folder, AlertCircle } from 'lucide-react';
import type { AnalysisReport } from '@/stores/analysisStore';

interface FileExplorerProps {
  report: AnalysisReport;
  selectedFile: string | null;
  onSelectFile: (file: string | null) => void;
}

interface TreeNode {
  name: string;
  path: string;
  isDir: boolean;
  children: TreeNode[];
  hasErrors: boolean;
  errorCount: number;
}

function buildTree(files: string[], issues: { file: string }[]): TreeNode[] {
  const root: TreeNode[] = [];
  const issueMap = new Map<string, number>();
  issues.forEach((i) => issueMap.set(i.file, (issueMap.get(i.file) || 0) + 1));

  files.forEach((filePath) => {
    const parts = filePath.split('/');
    let current = root;

    parts.forEach((part, idx) => {
      const isLast = idx === parts.length - 1;
      const existing = current.find((n) => n.name === part);
      if (existing) {
        if (!isLast) current = existing.children;
        if (isLast) {
          existing.hasErrors = (issueMap.get(filePath) || 0) > 0;
          existing.errorCount = issueMap.get(filePath) || 0;
        }
      } else {
        const fullPath = parts.slice(0, idx + 1).join('/');
        const node: TreeNode = {
          name: part,
          path: fullPath,
          isDir: !isLast,
          children: [],
          hasErrors: isLast ? (issueMap.get(filePath) || 0) > 0 : false,
          errorCount: isLast ? issueMap.get(filePath) || 0 : 0,
        };
        current.push(node);
        if (!isLast) current = node.children;
      }
    });
  });

  // Mark dirs with errors
  const markDirErrors = (nodes: TreeNode[]): boolean => {
    let hasErrors = false;
    nodes.forEach((n) => {
      if (n.isDir) {
        n.hasErrors = markDirErrors(n.children);
        if (n.hasErrors) hasErrors = true;
      } else if (n.hasErrors) {
        hasErrors = true;
      }
    });
    return hasErrors;
  };
  markDirErrors(root);

  return root;
}

function TreeItem({
  node,
  depth,
  selectedFile,
  onSelectFile,
}: {
  node: TreeNode;
  depth: number;
  selectedFile: string | null;
  onSelectFile: (file: string | null) => void;
}) {
  const isSelected = selectedFile === node.path;

  return (
    <>
      <motion.button
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
        onClick={() => !node.isDir && onSelectFile(isSelected ? null : node.path)}
        className={`w-full text-left flex items-center gap-2 py-1.5 px-3 text-sm rounded-lg transition-colors ${
          isSelected
            ? 'bg-primary/10 text-primary'
            : 'text-secondary-foreground hover:bg-white/[0.04]'
        }`}
        style={{ paddingLeft: `${depth * 16 + 12}px` }}
      >
        {node.isDir ? (
          <Folder className="w-4 h-4 text-muted-foreground shrink-0" />
        ) : (
          <FileText className="w-4 h-4 text-muted-foreground shrink-0" />
        )}
        <span className="font-mono text-xs truncate">{node.name}</span>
        {node.hasErrors && !node.isDir && (
          <span className="ml-auto flex items-center gap-1">
            <AlertCircle className="w-3 h-3 text-destructive" />
            <span className="text-xs text-destructive font-mono">{node.errorCount}</span>
          </span>
        )}
      </motion.button>
      {node.isDir &&
        node.children.map((child) => (
          <TreeItem
            key={child.path}
            node={child}
            depth={depth + 1}
            selectedFile={selectedFile}
            onSelectFile={onSelectFile}
          />
        ))}
    </>
  );
}

export function FileExplorer({ report, selectedFile, onSelectFile }: FileExplorerProps) {
  const tree = buildTree(report.files, report.issues);

  return (
    <div className="space-y-1">
      <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider px-3 mb-3">
        Project Files
      </p>
      {tree.map((node) => (
        <TreeItem
          key={node.path}
          node={node}
          depth={0}
          selectedFile={selectedFile}
          onSelectFile={onSelectFile}
        />
      ))}
    </div>
  );
}
