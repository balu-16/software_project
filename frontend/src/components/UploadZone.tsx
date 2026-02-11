import { useCallback, useState } from 'react';
import { motion } from 'framer-motion';
import { Upload, FileArchive } from 'lucide-react';
import { useAnalysisStore } from '@/stores/analysisStore';

export function UploadZone() {
  const [isDragging, setIsDragging] = useState(false);
  const startAnalysis = useAnalysisStore((s) => s.startAnalysis);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      const file = e.dataTransfer.files[0];
      if (file && file.name.toLowerCase().endsWith('.zip')) {
        startAnalysis(file);
      }
    },
    [startAnalysis]
  );

  const handleFileSelect = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file && file.name.toLowerCase().endsWith('.zip')) {
        startAnalysis(file);
      }
    },
    [startAnalysis]
  );

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="flex items-center justify-center p-8"
    >
      <label
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className="cursor-pointer w-full max-w-2xl"
      >
        <motion.div
          animate={{
            borderColor: isDragging ? 'hsl(175, 80%, 50%)' : 'hsl(225, 15%, 18%)',
            boxShadow: isDragging
              ? '0 0 60px hsl(175 80% 50% / 0.2), inset 0 0 60px hsl(175 80% 50% / 0.05)'
              : '0 0 0px transparent',
          }}
          className="relative rounded-2xl border-2 border-dashed p-16 text-center transition-colors glass"
        >
          <motion.div
            animate={{ scale: isDragging ? 1.1 : 1 }}
            className="flex flex-col items-center gap-6"
          >
            <div className="relative">
              <motion.div
                animate={{ rotate: isDragging ? 180 : 0 }}
                transition={{ duration: 0.5 }}
                className="w-20 h-20 rounded-2xl bg-primary/10 flex items-center justify-center"
              >
                {isDragging ? (
                  <FileArchive className="w-10 h-10 text-primary" />
                ) : (
                  <Upload className="w-10 h-10 text-primary" />
                )}
              </motion.div>
              <motion.div
                animate={{ scale: [1, 1.3, 1], opacity: [0.3, 0.6, 0.3] }}
                transition={{ duration: 2, repeat: Infinity }}
                className="absolute inset-0 rounded-2xl bg-primary/10 -z-10"
              />
            </div>

            <div>
              <p className="text-xl font-semibold text-foreground mb-2">
                {isDragging ? 'Release to upload' : 'Drop your project ZIP here'}
              </p>
              <p className="text-muted-foreground">
                or click to browse • Max 20MB • .zip files only
              </p>
            </div>
          </motion.div>

          <input
            type="file"
            accept=".zip"
            onChange={handleFileSelect}
            className="hidden"
          />
        </motion.div>
      </label>
    </motion.div>
  );
}
