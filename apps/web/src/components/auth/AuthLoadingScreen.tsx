import React from 'react';
import { Leaf, Loader2 } from 'lucide-react';
import { motion, useReducedMotion } from 'framer-motion';

export const AuthLoadingScreen: React.FC = () => {
  const shouldReduceMotion = useReducedMotion();

  return (
    <div className="min-h-screen w-screen bg-[#F7F5EF] text-[#202A24] font-sans flex flex-col items-center justify-center select-none">
      <motion.div
        initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, scale: 0.95 }}
        animate={shouldReduceMotion ? { opacity: 1 } : { opacity: 1, scale: 1 }}
        transition={{ duration: 0.2 }}
        className="flex flex-col items-center text-center p-8 max-w-sm"
      >
        <div
          aria-label="CodeX Logo"
          className="w-12 h-12 rounded-2xl bg-[#174C3C] text-[#E4E8DF] flex items-center justify-center font-bold shadow-card mb-4"
        >
          <Leaf className="w-6 h-6 text-[#76B69A]" />
        </div>

        <div className="flex items-center gap-1.5 mb-2">
          <span className="text-base font-semibold text-[#174C3C] tracking-tight">CodeX Studio</span>
          <span className="text-[10px] bg-[#E4E8DF] text-[#174C3C] px-1.5 py-0.2 rounded font-medium">
            AI Platform
          </span>
        </div>

        <div className="flex items-center gap-2 text-xs text-[#68736B] mt-4">
          <Loader2 className="w-4 h-4 animate-spin text-[#174C3C]" />
          <span>Restoring studio session...</span>
        </div>
      </motion.div>
    </div>
  );
};
