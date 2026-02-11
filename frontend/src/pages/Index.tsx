import { motion } from 'framer-motion';
import { ArrowRight, Brain, Shield, Gauge } from 'lucide-react';
import { Link } from 'react-router-dom';
import { HeroBackground } from '@/components/HeroBackground';
import { FeatureCard } from '@/components/FeatureCard';
import { ThemeToggle } from '@/components/ThemeToggle';
import { Button } from '@/components/ui/button';

const features = [
  {
    icon: Brain,
    title: 'Hybrid Intelligence',
    description: 'Combines Pylint & ESLint static analysis with Llama 3.3 semantic reasoning for deeper, context-aware code insights.',
  },
  {
    icon: Shield,
    title: 'Security First',
    description: 'Every analysis runs in an isolated sandbox. Your code never touches shared infrastructure or third-party services.',
  },
  {
    icon: Gauge,
    title: 'Instant Health Score',
    description: 'Get a 0–100 health metric instantly. Understand your codebase quality at a glance with severity breakdowns.',
  },
];

const Index = () => {
  return (
    <div className="relative min-h-screen overflow-hidden">
      <HeroBackground />

      {/* Nav */}
      <motion.nav
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="relative z-10 flex items-center justify-between px-8 py-5 max-w-7xl mx-auto"
      >
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-primary/20 flex items-center justify-center">
            <Brain className="w-5 h-5 text-primary" />
          </div>
          <span className="text-lg font-bold text-foreground tracking-tight">
            CodeLens<span className="text-primary">AI</span>
          </span>
        </div>
        <div className="flex items-center gap-2">
          <ThemeToggle />
          <Link to="/auth">
            <Button variant="ghost" className="text-muted-foreground hover:text-foreground">
              Get Started
            </Button>
          </Link>
        </div>
      </motion.nav>

      {/* Hero */}
      <main className="relative z-10 max-w-7xl mx-auto px-8">
        <section className="pt-20 pb-32 text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.1 }}
          >
            <p className="text-sm font-mono text-primary mb-6 tracking-widest uppercase">
              AI-Powered Code Intelligence
            </p>
            <h1 className="text-5xl md:text-7xl font-extrabold text-foreground leading-[1.1] mb-6 max-w-4xl mx-auto">
              Your Intelligent{' '}
              <span className="text-gradient glow-text">AI Code Reviewer</span>
            </h1>
            <p className="text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto mb-10 leading-relaxed">
              Upload your project. Get instant, actionable feedback powered by
              static analysis and large language model reasoning.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
            className="flex items-center justify-center gap-4 flex-wrap"
          >
            <Link to="/auth">
              <Button size="lg" className="glow-primary text-base px-8 py-6 font-semibold">
                Analyze Project
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
            <Button
              variant="outline"
              size="lg"
              className="text-base px-8 py-6 border-border/50 text-muted-foreground hover:text-foreground hover:border-border"
              onClick={() => {
                window.location.href = '/auth';
              }}
            >
              View Demo
            </Button>
          </motion.div>
        </section>

        {/* Feature Grid */}
        <section className="pb-32">
          <div className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto">
            {features.map((feature, i) => (
              <FeatureCard key={feature.title} {...feature} index={i} />
            ))}
          </div>
        </section>

        {/* Footer */}
        <footer className="border-t border-border py-8 text-center">
          <p className="text-sm text-muted-foreground">
            © 2026 CodeLens AI — Built with intelligence.
          </p>
        </footer>
      </main>
    </div>
  );
};

export default Index;
