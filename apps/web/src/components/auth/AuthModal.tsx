import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Mail, Lock, User as UserIcon, Loader2, AlertCircle, ArrowRight } from 'lucide-react';
import { useAuthStore } from '../../stores/useAuthStore';

interface AuthModalProps {
  isOpen: boolean;
  onClose: () => void;
  initialMode?: 'login' | 'register';
}

export const AuthModal: React.FC<AuthModalProps> = ({ isOpen, onClose, initialMode = 'login' }) => {
  const [mode, setMode] = useState<'login' | 'register'>(initialMode);
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const { login, register, isLoading, authError } = useAuthStore();

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (mode === 'login') {
      const ok = await login(email, password);
      if (ok) onClose();
    } else {
      const ok = await register(email, name, password);
      if (ok) onClose();
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.16 }}
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#202A24]/50 backdrop-blur-sm"
          onClick={(e) => {
            if (e.target === e.currentTarget) onClose();
          }}
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: 8 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: 6 }}
            transition={{ type: 'spring', damping: 28, stiffness: 350 }}
            className="relative w-full max-w-md bg-[#FFFEFA] border border-[#E3E5DD] rounded-2xl p-6 shadow-xl font-sans text-[#202A24]"
          >
          {/* Close Button */}
          <button
            onClick={onClose}
            className="absolute top-4 right-4 text-[#8E9991] hover:text-[#202A24] transition-colors"
          >
            <X className="w-5 h-5" />
          </button>

          {/* Modal Header */}
          <div className="mb-6">
            <span className="text-[11px] font-semibold uppercase tracking-wider bg-[#E4E8DF] text-[#174C3C] px-2.5 py-0.5 rounded-full">
              Account Access
            </span>
            <h3 className="text-lg font-semibold text-[#202A24] mt-2">
              {mode === 'login' ? 'Sign In to CodeX' : 'Create an Account'}
            </h3>
            <p className="text-xs text-[#68736B] mt-1">
              {mode === 'login'
                ? 'Access your saved workspaces and isolated project data.'
                : 'Create projects and isolate your company records.'}
            </p>
          </div>

          {/* Error Message */}
          {authError && (
            <div className="mb-4 p-3 bg-[#FDF2F2] border border-[#E8A4A4] rounded-lg flex items-start gap-2.5 text-xs text-[#B84242]">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5 text-[#B84242]" />
              <div className="leading-relaxed">{authError}</div>
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'register' && (
              <div>
                <label className="block text-xs font-semibold text-[#202A24] mb-1.5">
                  Full Name
                </label>
                <div className="relative">
                  <UserIcon className="w-4 h-4 text-[#8E9991] absolute left-3 top-3" />
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Jane Doe"
                    className="w-full bg-[#F3F3EC] border border-[#E3E5DD] focus:border-[#174C3C] focus:bg-[#FFFEFA] pl-9 pr-3.5 py-2.5 text-xs text-[#202A24] rounded-lg outline-none transition-colors"
                  />
                </div>
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-[#202A24] mb-1.5">
                Work Email
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-[#8E9991] absolute left-3 top-3" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@company.com"
                  className="w-full bg-[#F3F3EC] border border-[#E3E5DD] focus:border-[#174C3C] focus:bg-[#FFFEFA] pl-9 pr-3.5 py-2.5 text-xs text-[#202A24] rounded-lg outline-none transition-colors"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-[#202A24] mb-1.5">
                Password
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 text-[#8E9991] absolute left-3 top-3" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••••••"
                  minLength={8}
                  className="w-full bg-[#F3F3EC] border border-[#E3E5DD] focus:border-[#174C3C] focus:bg-[#FFFEFA] pl-9 pr-3.5 py-2.5 text-xs text-[#202A24] rounded-lg outline-none transition-colors"
                />
              </div>
              {mode === 'register' && (
                <span className="text-[11px] text-[#68736B] mt-1 block">Minimum 8 characters</span>
              )}
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full mt-2 py-2.5 px-4 bg-[#174C3C] hover:bg-[#103A2D] text-white text-xs font-semibold uppercase tracking-wider rounded-lg flex items-center justify-center gap-2 transition-colors disabled:opacity-40 shadow-card cursor-pointer"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-[#E4E8DF]" />
                  <span>Processing...</span>
                </>
              ) : (
                <>
                  <span>{mode === 'login' ? 'Sign In' : 'Create Account'}</span>
                  <ArrowRight className="w-4 h-4 text-[#E4E8DF]" />
                </>
              )}
            </button>
          </form>

          {/* Toggle Login/Register */}
          <div className="mt-5 pt-4 border-t border-[#ECEEE7] text-center text-xs text-[#68736B]">
            {mode === 'login' ? (
              <span>
                Don't have an account?{' '}
                <button
                  type="button"
                  onClick={() => setMode('register')}
                  className="text-[#174C3C] font-semibold hover:underline ml-1"
                >
                  Create one
                </button>
              </span>
            ) : (
              <span>
                Already have an account?{' '}
                <button
                  type="button"
                  onClick={() => setMode('login')}
                  className="text-[#174C3C] font-semibold hover:underline ml-1"
                >
                  Sign in
                </button>
              </span>
            )}
          </div>
        </motion.div>
      </motion.div>
    )}
  </AnimatePresence>
);
};
