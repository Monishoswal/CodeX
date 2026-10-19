import React, { useState } from 'react';
import { motion, useReducedMotion } from 'framer-motion';
import {
  Leaf,
  Mail,
  Lock,
  User as UserIcon,
  Eye,
  EyeOff,
  ArrowRight,
  Loader2,
  AlertCircle,
  ShieldCheck,
  CheckCircle2,
  Workflow,
  Sparkles,
} from 'lucide-react';
import { useAuthStore } from '../../stores/useAuthStore';
import { KineticMeshBackground } from '../motion/KineticMeshBackground';

interface SignInPageProps {
  onSuccess?: () => void;
  initialMode?: 'login' | 'register';
}

export const SignInPage: React.FC<SignInPageProps> = ({
  onSuccess,
  initialMode = 'login',
}) => {
  const [mode, setMode] = useState<'login' | 'register'>(initialMode);
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);

  const { login, register, isLoading, authError, clearError } = useAuthStore();
  const shouldReduceMotion = useReducedMotion();

  const handleModeSwitch = (newMode: 'login' | 'register') => {
    setMode(newMode);
    clearError();
    setLocalError(null);
  };

  const validateForm = (): boolean => {
    if (!email.trim()) {
      setLocalError('Please enter your email address.');
      return false;
    }
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email.trim())) {
      setLocalError('Please enter a valid email address.');
      return false;
    }
    if (mode === 'register' && !name.trim()) {
      setLocalError('Please enter your name.');
      return false;
    }
    if (!password) {
      setLocalError('Please enter your password.');
      return false;
    }
    if (mode === 'register' && password.length < 8) {
      setLocalError('Password must be at least 8 characters long.');
      return false;
    }
    return true;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    clearError();
    setLocalError(null);

    if (!validateForm()) return;

    if (mode === 'login') {
      const ok = await login(email.trim(), password);
      if (ok && onSuccess) {
        onSuccess();
      }
    } else {
      const ok = await register(email.trim(), name.trim(), password);
      if (ok && onSuccess) {
        onSuccess();
      }
    }
  };

  const displayedError = localError || authError;

  return (
    <div className="min-h-screen w-full bg-[#F7F5EF] text-[#202A24] font-sans flex flex-col justify-between overflow-x-hidden select-none relative">
      {/* Cool Animated Motion & Interactive Particle Canvas Background */}
      <KineticMeshBackground activeStep="signin" />

      {/* Top Minimal Branding Header */}

      <header className="w-full px-6 py-4 flex items-center justify-between border-b border-[#E3E5DD]/70 bg-[#FFFEFA]/80 backdrop-blur-sm z-20">
        <div className="flex items-center gap-2.5">
          <div
            aria-label="CodeX Logo"
            className="w-8 h-8 rounded-lg bg-[#174C3C] text-[#E4E8DF] flex items-center justify-center font-bold text-sm shadow-sm"
          >
            <Leaf className="w-4 h-4 text-[#76B69A]" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="text-base font-semibold text-[#174C3C] tracking-tight">CodeX</span>
              <span className="text-[10px] bg-[#E4E8DF] text-[#174C3C] px-1.5 py-0.2 rounded font-medium">
                Studio
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs text-[#68736B]">
          <span className="w-2 h-2 rounded-full bg-[#76B69A]"></span>
          <span className="hidden sm:inline">AI Workflow Platform</span>
        </div>
      </header>

      {/* Main Two-Column Container */}
      <main className="flex-1 flex items-center justify-center p-4 sm:p-8 lg:p-12 z-10">
        <div className="w-full max-w-5xl grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Left Column: Brand & Product Overview (Desktop Only) */}
          <motion.div
            initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, x: -16 }}
            animate={shouldReduceMotion ? { opacity: 1 } : { opacity: 1, x: 0 }}
            transition={{ duration: 0.35, ease: [0.2, 0, 0, 1] }}
            className="hidden lg:flex lg:col-span-6 flex-col justify-between p-8 xl:p-10 bg-[#174C3C] text-[#F7F5EF] rounded-3xl shadow-xl min-h-[560px] relative overflow-hidden"
          >
            {/* Subtle background glow */}
            <div className="absolute top-0 right-0 w-72 h-72 bg-[#76B69A]/15 rounded-full blur-3xl pointer-events-none" />
            <div className="absolute bottom-0 left-0 w-64 h-64 bg-[#103A2D]/50 rounded-full blur-2xl pointer-events-none" />

            <div className="relative z-10">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#28624E]/80 border border-[#76B69A]/30 text-xs font-medium text-[#E4E8DF]">
                <Sparkles className="w-3.5 h-3.5 text-[#76B69A]" />
                <span>AI Workflow Compiler</span>
              </div>

              <h1 className="text-2xl xl:text-3xl font-bold tracking-tight text-[#FFFEFA] mt-5 leading-snug">
                From natural English specifications to verified, full-stack software.
              </h1>

              <p className="text-sm text-[#A3C2B3] mt-3 leading-relaxed">
                CodeX transforms your ideas into strictly-typed logical workflow DAGs and generates fully functional, verifiable applications without hallucinated logic.
              </p>

              {/* Feature Highlights */}
              <div className="mt-8 space-y-3.5">
                <div className="flex items-start gap-3 text-xs">
                  <div className="w-5 h-5 rounded-full bg-[#28624E] flex items-center justify-center shrink-0 mt-0.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-[#76B69A]" />
                  </div>
                  <div>
                    <strong className="text-[#FFFEFA] font-semibold">Typed Workflow DAGs:</strong>
                    <span className="text-[#A3C2B3] ml-1">Verified node execution with instant bit-for-bit replay.</span>
                  </div>
                </div>

                <div className="flex items-start gap-3 text-xs">
                  <div className="w-5 h-5 rounded-full bg-[#28624E] flex items-center justify-center shrink-0 mt-0.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-[#76B69A]" />
                  </div>
                  <div>
                    <strong className="text-[#FFFEFA] font-semibold">Independent Verification:</strong>
                    <span className="text-[#A3C2B3] ml-1">Automated test oracles catch schema flaws and edge anomalies.</span>
                  </div>
                </div>

                <div className="flex items-start gap-3 text-xs">
                  <div className="w-5 h-5 rounded-full bg-[#28624E] flex items-center justify-center shrink-0 mt-0.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-[#76B69A]" />
                  </div>
                  <div>
                    <strong className="text-[#FFFEFA] font-semibold">Clean Export:</strong>
                    <span className="text-[#A3C2B3] ml-1">Ready-to-deploy FastAPI backends and interactive web interfaces.</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Pipeline Preview Card */}
            <div className="relative z-10 mt-8 p-4 bg-[#103A2D]/70 border border-[#28624E] rounded-2xl">
              <div className="flex items-center justify-between text-[11px] font-mono text-[#A3C2B3] mb-3">
                <span className="flex items-center gap-1.5">
                  <Workflow className="w-3.5 h-3.5 text-[#76B69A]" />
                  <span>Pipeline Architecture</span>
                </span>
                <span className="text-[#76B69A]">Zero Hallucinations</span>
              </div>

              <div className="grid grid-cols-3 gap-2 text-center text-[11px]">
                <div className="p-2 bg-[#174C3C] border border-[#28624E] rounded-lg">
                  <div className="font-semibold text-[#FFFEFA]">01. Intent</div>
                  <div className="text-[10px] text-[#A3C2B3] mt-0.5">Plain English</div>
                </div>
                <div className="p-2 bg-[#174C3C] border border-[#76B69A]/40 rounded-lg">
                  <div className="font-semibold text-[#76B69A]">02. Workflow</div>
                  <div className="text-[10px] text-[#E4E8DF] mt-0.5">Typed DAG</div>
                </div>
                <div className="p-2 bg-[#174C3C] border border-[#28624E] rounded-lg">
                  <div className="font-semibold text-[#FFFEFA]">03. Build</div>
                  <div className="text-[10px] text-[#A3C2B3] mt-0.5">Verified App</div>
                </div>
              </div>
            </div>

            {/* Bottom trust indicator */}
            <div className="relative z-10 pt-4 flex items-center justify-between text-[11px] text-[#A3C2B3] border-t border-[#1E5443]">
              <span className="flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-[#76B69A]" />
                <span>Verified AI Runtime Active</span>
              </span>
              <span>CodeX v2.4</span>
            </div>
          </motion.div>

          {/* Right Column: Clean Dedicated Sign In Form */}
          <motion.div
            initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: 12 }}
            animate={shouldReduceMotion ? { opacity: 1 } : { opacity: 1, y: 0 }}
            transition={{ duration: 0.35, ease: [0.2, 0, 0, 1] }}
            className="lg:col-span-6 w-full max-w-md mx-auto"
          >
            <div className="bg-[#FFFEFA] border border-[#E3E5DD] rounded-3xl p-7 sm:p-9 shadow-card">
              {/* Form Title & Context */}
              <div className="mb-6">
                <span className="text-[11px] font-semibold uppercase tracking-wider bg-[#E4E8DF] text-[#174C3C] px-2.5 py-0.5 rounded-full">
                  Studio Access
                </span>
                <h2 className="text-xl sm:text-2xl font-bold text-[#202A24] mt-2.5 tracking-tight">
                  {mode === 'login' ? 'Sign In to CodeX' : 'Create an Account'}
                </h2>
                <p className="text-xs sm:text-sm text-[#68736B] mt-1 leading-relaxed">
                  {mode === 'login'
                    ? 'Enter your credentials to access your workflows and workspaces.'
                    : 'Create your developer account to begin building production workflows.'}
                </p>
              </div>

              {/* Mode Toggle Switcher */}
              <div className="flex items-center p-1 bg-[#F3F3EC] border border-[#E3E5DD] rounded-xl mb-5">
                <button
                  type="button"
                  onClick={() => handleModeSwitch('login')}
                  className={`flex-1 py-1.5 text-xs font-semibold rounded-lg transition-colors relative text-center ${
                    mode === 'login' ? 'text-[#174C3C]' : 'text-[#68736B] hover:text-[#202A24]'
                  }`}
                >
                  {mode === 'login' && (
                    <motion.div
                      layoutId="authTabIndicator"
                      transition={{ type: 'spring', stiffness: 500, damping: 35 }}
                      className="absolute inset-0 bg-[#FFFEFA] border border-[#CBD0C4] rounded-lg shadow-subtle z-0"
                    />
                  )}
                  <span className="relative z-10">Sign In</span>
                </button>

                <button
                  type="button"
                  onClick={() => handleModeSwitch('register')}
                  className={`flex-1 py-1.5 text-xs font-semibold rounded-lg transition-colors relative text-center ${
                    mode === 'register' ? 'text-[#174C3C]' : 'text-[#68736B] hover:text-[#202A24]'
                  }`}
                >
                  {mode === 'register' && (
                    <motion.div
                      layoutId="authTabIndicator"
                      transition={{ type: 'spring', stiffness: 500, damping: 35 }}
                      className="absolute inset-0 bg-[#FFFEFA] border border-[#CBD0C4] rounded-lg shadow-subtle z-0"
                    />
                  )}
                  <span className="relative z-10">Create Account</span>
                </button>
              </div>

              {/* Error Notice */}
              {displayedError && (
                <div className="mb-4 p-3.5 bg-[#FDF2F2] border border-[#E8A4A4] rounded-xl flex items-start gap-2.5 text-xs text-[#B84242]">
                  <AlertCircle className="w-4 h-4 shrink-0 mt-0.5 text-[#B84242]" />
                  <div className="leading-relaxed font-medium">{displayedError}</div>
                </div>
              )}

              {/* Credentials Form */}
              <form onSubmit={handleSubmit} className="space-y-4">
                {mode === 'register' && (
                  <div>
                    <label className="block text-xs font-medium text-[#202A24] mb-1.5">
                      Full Name
                    </label>
                    <div className="relative">
                      <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#8E9991]">
                        <UserIcon className="w-4 h-4" />
                      </div>
                      <input
                        type="text"
                        required
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="Alex Developer"
                        className="w-full pl-10 pr-3.5 py-2.5 text-xs bg-[#F3F3EC] border border-[#E3E5DD] rounded-xl text-[#202A24] placeholder-[#8E9991] focus:bg-[#FFFEFA] focus:border-[#174C3C] outline-none transition-all"
                      />
                    </div>
                  </div>
                )}

                <div>
                  <label className="block text-xs font-medium text-[#202A24] mb-1.5">
                    Email Address
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#8E9991]">
                      <Mail className="w-4 h-4" />
                    </div>
                    <input
                      type="email"
                      required
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="alex@example.com"
                      className="w-full pl-10 pr-3.5 py-2.5 text-xs bg-[#F3F3EC] border border-[#E3E5DD] rounded-xl text-[#202A24] placeholder-[#8E9991] focus:bg-[#FFFEFA] focus:border-[#174C3C] outline-none transition-all"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-medium text-[#202A24] mb-1.5">
                    Password
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#8E9991]">
                      <Lock className="w-4 h-4" />
                    </div>
                    <input
                      type={showPassword ? 'text' : 'password'}
                      required
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="••••••••••••"
                      className="w-full pl-10 pr-10 py-2.5 text-xs bg-[#F3F3EC] border border-[#E3E5DD] rounded-xl text-[#202A24] placeholder-[#8E9991] focus:bg-[#FFFEFA] focus:border-[#174C3C] outline-none transition-all"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute inset-y-0 right-0 pr-3.5 flex items-center text-[#8E9991] hover:text-[#202A24] transition-colors"
                      tabIndex={-1}
                      aria-label={showPassword ? 'Hide password' : 'Show password'}
                    >
                      {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    </button>
                  </div>
                  {mode === 'register' && (
                    <p className="text-[11px] text-[#8E9991] mt-1 font-mono">
                      Must contain at least 8 characters
                    </p>
                  )}
                </div>

                <div className="pt-2">
                  <motion.button
                    type="submit"
                    disabled={isLoading}
                    whileHover={isLoading ? {} : { scale: 1.01 }}
                    whileTap={isLoading ? {} : { scale: 0.99 }}
                    className="w-full py-3 px-4 bg-[#174C3C] hover:bg-[#103A2D] text-white text-xs font-semibold rounded-xl flex items-center justify-center gap-2 transition-all disabled:opacity-40 shadow-card cursor-pointer"
                  >
                    {isLoading ? (
                      <>
                        <Loader2 className="w-4 h-4 animate-spin text-[#E4E8DF]" />
                        <span>Authenticating...</span>
                      </>
                    ) : (
                      <>
                        <span>{mode === 'login' ? 'Sign In to Studio' : 'Create Account'}</span>
                        <ArrowRight className="w-4 h-4 text-[#E4E8DF]" />
                      </>
                    )}
                  </motion.button>
                </div>
              </form>

              {/* Mode switch helper text */}
              <div className="mt-6 pt-4 border-t border-[#ECEEE7] text-center text-xs text-[#68736B]">
                {mode === 'login' ? (
                  <span>
                    New to CodeX?{' '}
                    <button
                      type="button"
                      onClick={() => handleModeSwitch('register')}
                      className="text-[#174C3C] font-semibold hover:underline ml-0.5"
                    >
                      Create an account
                    </button>
                  </span>
                ) : (
                  <span>
                    Already registered?{' '}
                    <button
                      type="button"
                      onClick={() => handleModeSwitch('login')}
                      className="text-[#174C3C] font-semibold hover:underline ml-0.5"
                    >
                      Sign in here
                    </button>
                  </span>
                )}
              </div>
            </div>
          </motion.div>
        </div>
      </main>

      {/* Footer */}
      <footer className="w-full px-6 py-3.5 border-t border-[#E3E5DD]/70 bg-[#FFFEFA]/60 text-center text-xs text-[#8E9991] z-20">
        <span>© 2026 CodeX Platform. AI Workflow Studio. All rights reserved.</span>
      </footer>
    </div>
  );
};
