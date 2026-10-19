import React, { useEffect, useMemo } from 'react';
import { ArrowRight, HelpCircle, Layers, CheckCircle, Loader2, AlertCircle, Compass } from 'lucide-react';
import { motion } from 'framer-motion';
import { useProjectStore } from '../../stores/useProjectStore';
import { deriveCanonicalUnderstanding } from '../../stores/domainUnderstanding';
import { ItemAttribution } from '../../types';

export const UnderstandingScreen: React.FC = () => {
  const {
    productUnderstanding,
    clarificationAnswers,
    setClarificationAnswer,
    compileWorkflow,
    isCompiling,
    compilationError,
    interpretPrompt,
    promptInput,
    currentProject,
    setActiveStep,
    unlockStep,
    completeStep,
  } = useProjectStore();

  useEffect(() => {
    if (!productUnderstanding && promptInput) {
      interpretPrompt();
    }
  }, [productUnderstanding, promptInput, interpretPrompt]);

  const fallbackUnderstanding = useMemo(() => {
    return deriveCanonicalUnderstanding(
      promptInput || currentProject?.prompt || currentProject?.name || '',
      currentProject?.name
    );
  }, [promptInput, currentProject]);

  const u = productUnderstanding || fallbackUnderstanding;

  const renderBadge = (attr: ItemAttribution) => {
    switch (attr) {
      case 'user_stated':
        return (
          <span className="text-[10px] bg-sage-soft text-forest border border-sage-muted/50 px-2 py-0.5 rounded-full font-medium">
            User-stated
          </span>
        );
      case 'ai_recommendation':
        return (
          <span className="text-[10px] bg-ivory text-charcoal-muted border border-border px-2 py-0.5 rounded-full font-medium">
            AI Proposed
          </span>
        );
      case 'assumption':
      default:
        return (
          <span className="text-[10px] bg-surface-2 text-charcoal-muted border border-border px-2 py-0.5 rounded-full font-medium">
            Assumption
          </span>
        );
    }
  };

  const handleNext = () => {
    completeStep('understanding');
    unlockStep('recommendations');
    setActiveStep('recommendations');
  };

  const handleCompileDirectly = async () => {
    const success = await compileWorkflow();
    if (success) {
      completeStep('understanding');
      unlockStep('specification');
      unlockStep('workflow');
      setActiveStep('specification');
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="p-8 max-w-6xl mx-auto space-y-8 font-sans text-charcoal"
    >
      {/* Header */}
      <div className="pb-6 border-b border-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-sage-soft text-forest">
              Stage 02
            </span>
            <span className="text-xs text-charcoal-muted font-medium">Rules & Logic Breakdown</span>
          </div>
          <h2 className="text-2xl font-bold text-charcoal mt-1.5 tracking-tight">
            Product Understanding
          </h2>
          <p className="text-sm text-charcoal-muted mt-0.5">
            Structured analysis of your requirements, input data contracts, and execution rules.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleCompileDirectly}
            disabled={isCompiling}
            className="flex items-center gap-2 bg-card border border-border hover:border-forest/40 text-charcoal px-4 py-2.5 rounded-xl text-sm font-medium transition-all shadow-sm disabled:opacity-40"
          >
            {isCompiling ? (
              <Loader2 className="w-4 h-4 animate-spin text-forest" />
            ) : (
              <Layers className="w-4 h-4 text-forest" />
            )}
            <span>Compile Spec</span>
          </button>

          <button
            onClick={handleNext}
            className="flex items-center gap-2 bg-forest hover:bg-forest-hover text-ivory px-4 py-2.5 rounded-xl text-sm font-medium shadow-sm transition-all active:scale-[0.98]"
          >
            <span>Recommendations</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {isCompiling && (
        <div className="p-3.5 bg-sage-soft/70 border border-sage/30 rounded-xl flex items-center gap-3 text-xs text-forest">
          <Loader2 className="w-4 h-4 shrink-0 animate-spin text-forest" />
          <span className="font-medium">AI compiler is analyzing intent and verifying requirements schema in the background...</span>
        </div>
      )}

      {compilationError && (
        <div className="p-4 bg-danger-bg border border-danger/30 rounded-xl flex items-start gap-3 text-xs text-danger">
          <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
          <div>
            <div className="font-semibold">Compilation Notice</div>
            <div className="text-xs mt-0.5 opacity-90 font-mono">{compilationError}</div>
          </div>
        </div>
      )}

      {/* Goal & Target Users */}
      <div className="p-6 border border-border bg-card rounded-2xl shadow-sm space-y-3">
        <div className="flex items-center justify-between pb-3 border-b border-border/60">
          <div className="flex items-center gap-2">
            <Compass className="w-4 h-4 text-forest" />
            <span className="text-xs font-semibold text-charcoal">System Goal & Purpose</span>
          </div>
          <span className="text-[10px] bg-sage-soft text-forest border border-sage-muted/50 px-2 py-0.5 rounded-full font-medium">
            User-stated
          </span>
        </div>
        <p className="text-sm text-charcoal leading-relaxed font-medium">
          {u?.goal || 'Automate CSV ingestion, validate records, detect missing fields, calculate monthly aggregates, and output a structured report.'}
        </p>
        {u?.summary && (
          <p className="text-xs text-charcoal-muted leading-relaxed">
            {u.summary}
          </p>
        )}
        {u?.target_users && u.target_users.length > 0 && (
          <div className="pt-2 flex items-center gap-2 flex-wrap text-xs">
            <span className="text-charcoal-muted font-medium">Target Users:</span>
            {u.target_users.map((user, i) => (
              <span
                key={i}
                className="bg-ivory border border-border text-charcoal px-2.5 py-0.5 rounded-full text-xs font-medium"
              >
                {user}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* 4 Quadrants: Inputs, Outputs, Rules, Assumptions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Inputs */}
        <div className="border border-border p-5 bg-card rounded-2xl shadow-sm space-y-3">
          <div className="flex items-center justify-between pb-3 border-b border-border/60">
            <h3 className="text-xs font-semibold text-charcoal">Inputs & Sources</h3>
            <span className="text-xs text-charcoal-muted font-mono">{u?.inputs?.length || 0} items</span>
          </div>
          <div className="space-y-2.5">
            {u?.inputs?.map((item) => (
              <div key={item.id} className="p-3 bg-ivory border border-border/80 rounded-xl text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-charcoal">{item.title}</span>
                  {renderBadge(item.attribution)}
                </div>
                <p className="text-xs text-charcoal-muted leading-relaxed">{item.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Outputs */}
        <div className="border border-border p-5 bg-card rounded-2xl shadow-sm space-y-3">
          <div className="flex items-center justify-between pb-3 border-b border-border/60">
            <h3 className="text-xs font-semibold text-charcoal">Expected Outputs</h3>
            <span className="text-xs text-charcoal-muted font-mono">{u?.outputs?.length || 0} items</span>
          </div>
          <div className="space-y-2.5">
            {u?.outputs?.map((item) => (
              <div key={item.id} className="p-3 bg-ivory border border-border/80 rounded-xl text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-charcoal">{item.title}</span>
                  {renderBadge(item.attribution)}
                </div>
                <p className="text-xs text-charcoal-muted leading-relaxed">{item.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Business Rules */}
        <div className="border border-border p-5 bg-card rounded-2xl shadow-sm space-y-3">
          <div className="flex items-center justify-between pb-3 border-b border-border/60">
            <h3 className="text-xs font-semibold text-charcoal">Validation & Rules</h3>
            <span className="text-xs text-charcoal-muted font-mono">{u?.business_rules?.length || 0} items</span>
          </div>
          <div className="space-y-2.5">
            {u?.business_rules?.map((item) => (
              <div key={item.id} className="p-3 bg-ivory border border-border/80 rounded-xl text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-charcoal">{item.title}</span>
                  {renderBadge(item.attribution)}
                </div>
                <p className="text-xs text-charcoal-muted leading-relaxed">{item.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Working Assumptions */}
        <div className="border border-border p-5 bg-card rounded-2xl shadow-sm space-y-3">
          <div className="flex items-center justify-between pb-3 border-b border-border/60">
            <h3 className="text-xs font-semibold text-charcoal">Working Assumptions</h3>
            <span className="text-xs text-charcoal-muted font-mono">{u?.assumptions?.length || 0} items</span>
          </div>
          <div className="space-y-2.5">
            {u?.assumptions?.map((item) => (
              <div key={item.id} className="p-3 bg-ivory border border-border/80 rounded-xl text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-charcoal">{item.title}</span>
                  {renderBadge(item.attribution)}
                </div>
                <p className="text-xs text-charcoal-muted leading-relaxed">{item.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Clarification Questions (Max 3) */}
      {u?.clarifications && u.clarifications.length > 0 && (
        <div className="p-6 border border-border bg-card rounded-2xl shadow-sm space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-border/60">
            <h3 className="text-sm font-semibold text-charcoal flex items-center gap-2">
              <HelpCircle className="w-4 h-4 text-forest" />
              <span>Design Clarifications ({u.clarifications.length} Pending)</span>
            </h3>
            <span className="text-xs text-charcoal-muted font-medium">
              Configure preferences before compilation
            </span>
          </div>

          <div className="space-y-4">
            {u.clarifications.map((cq) => {
              const currentVal = clarificationAnswers[cq.id] || cq.selected_choice || cq.default_choice;
              return (
                <div key={cq.id} className="p-4 bg-ivory border border-border/80 rounded-xl text-xs space-y-2.5">
                  <div className="font-semibold text-charcoal text-sm">{cq.question}</div>
                  {cq.context && <p className="text-xs text-charcoal-muted">{cq.context}</p>}

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-1">
                    {cq.options.map((option, optIdx) => {
                      const isSelected = currentVal === option;
                      return (
                        <button
                          key={optIdx}
                          type="button"
                          onClick={() => setClarificationAnswer(cq.id, option)}
                          className={`p-3 rounded-xl border text-left flex items-start gap-2.5 transition-all text-xs ${
                            isSelected
                              ? 'bg-sage-soft text-forest font-semibold border-forest shadow-sm'
                              : 'bg-card border-border text-charcoal hover:border-forest/40'
                          }`}
                        >
                          <CheckCircle
                            className={`w-4 h-4 mt-0.5 shrink-0 ${
                              isSelected ? 'text-forest' : 'text-charcoal-muted/40'
                            }`}
                          />
                          <span className="text-xs">{option}</span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </motion.div>
  );
};
