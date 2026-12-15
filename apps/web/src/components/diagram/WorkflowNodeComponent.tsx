import React, { memo } from 'react';
import { motion } from 'framer-motion';
import { Handle, Position, NodeProps, Node } from '@xyflow/react';
import {
  FileText,
  Filter,
  CheckCircle2,
  XCircle,
  Clock,
  Sparkles,
  BarChart3,
  ShieldCheck,
  AlertTriangle,
  RotateCcw,
} from 'lucide-react';
import { WorkflowNodeData, CATEGORY_STYLES } from './types';

const CATEGORY_ICONS: Record<string, React.ComponentType<{ className?: string }>> = {
  trigger: Clock,
  ingest: FileText,
  validate: ShieldCheck,
  transform: Filter,
  aggregate: BarChart3,
  branch: Sparkles,
  quality: CheckCircle2,
  output: BarChart3,
};

export const WorkflowNodeComponent: React.FC<NodeProps<Node<WorkflowNodeData>>> = memo(({ data, selected, targetPosition, sourcePosition }) => {
  const categoryStyle = CATEGORY_STYLES[data.category] || CATEGORY_STYLES.validate;
  const IconComponent = CATEGORY_ICONS[data.category] || FileText;

  const isSuccess = data.status === 'success';
  const isFailed = data.status === 'failed';
  const isRunning = data.status === 'running';
  const isSkipped = data.status === 'skipped';
  const isDarkNode = isRunning || isSuccess;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.96 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.18, ease: 'easeOut' }}
      className={`w-72 rounded-xl border transition-all duration-300 select-none shadow-sm relative overflow-hidden ${
        isRunning
          ? 'bg-black text-white border-black ring-2 ring-black/60 shadow-2xl scale-[1.02]'
          : isSuccess
          ? 'bg-black text-white border-[#27272a] shadow-lg'
          : selected
          ? 'bg-[#FAF9F5] border-forest ring-2 ring-sage-soft shadow-md text-charcoal'
          : isFailed
          ? 'bg-card border-danger/60 ring-1 ring-danger/30 text-charcoal'
          : 'bg-card border-border hover:border-forest/40 text-charcoal'
      }`}
    >
      {/* Execution progress indicator */}
      {isRunning && (
        <motion.div
          initial={{ x: '-100%' }}
          animate={{ x: '100%' }}
          transition={{ repeat: Infinity, duration: 1.0, ease: 'easeInOut' }}
          className="absolute top-0 left-0 w-full h-[2px] bg-white/90 z-10"
        />
      )}

      {/* Target Handle */}
      <Handle
        type="target"
        position={targetPosition || Position.Left}
        className={`w-2.5 h-2.5 border-2 border-white transition-colors duration-300 ${
          isDarkNode ? '!bg-black' : '!bg-forest'
        }`}
      />

      {/* Node Header */}
      <div className="p-3.5">
        <div className="flex items-center justify-between mb-1.5">
          <div className="flex items-center gap-1.5">
            {typeof data.stepNumber === 'number' && (
              <span
                className={`text-[9px] font-mono font-bold px-1.5 py-0.5 rounded ${
                  isDarkNode
                    ? 'bg-white/20 text-white'
                    : 'bg-[#174C3C]/10 text-[#174C3C]'
                }`}
              >
                {String(data.stepNumber).padStart(2, '0')}
              </span>
            )}
            <span
              className={`text-[9px] uppercase font-semibold tracking-wider px-1.5 py-0.5 rounded border transition-colors duration-300 ${
                isDarkNode
                  ? 'bg-white/10 text-white border-white/20'
                  : `${categoryStyle.bg} ${categoryStyle.text} ${categoryStyle.border}`
              }`}
            >
              {categoryStyle.label}
            </span>
          </div>

          {/* Status Indicator */}
          {isRunning && (
            <span className="text-[10px] text-white font-medium flex items-center gap-1">
              <RotateCcw className="w-3 h-3 animate-spin text-white" />
              <span>Running</span>
            </span>
          )}
          {isSuccess && (
            <motion.span
              initial={{ scale: 0.85, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ type: 'spring', stiffness: 400, damping: 25 }}
              className="text-[10px] text-emerald-400 font-semibold flex items-center gap-1"
            >
              <CheckCircle2 className="w-3 h-3 text-emerald-400" />
              <span>{data.durationMs}ms</span>
            </motion.span>
          )}
          {isFailed && (
            <span className="text-[10px] text-danger font-semibold flex items-center gap-1">
              <XCircle className="w-3 h-3" />
              <span>Failed</span>
            </span>
          )}
          {isSkipped && (
            <span className="text-[10px] text-charcoal-muted font-medium">
              Skipped
            </span>
          )}
        </div>

        {/* Node Label & Icon */}
        <div className="flex items-start gap-2 mt-1">
          <IconComponent
            className={`w-4 h-4 shrink-0 mt-0.5 transition-colors duration-300 ${
              isDarkNode ? 'text-white' : 'text-forest'
            }`}
          />
          <h4
            className={`text-xs font-semibold leading-snug transition-colors duration-300 ${
              isDarkNode ? 'text-white' : 'text-charcoal'
            }`}
            title={data.label}
          >
            {data.label}
          </h4>
        </div>

        {/* Plain-English Step Description */}
        {data.description && (
          <p
            className={`mt-1.5 text-[11px] leading-relaxed line-clamp-2 transition-colors duration-300 ${
              isDarkNode ? 'text-white/75' : 'text-charcoal-muted'
            }`}
            title={data.description}
          >
            {data.description}
          </p>
        )}

        {/* Typed Port Indicator */}
        <div
          className={`flex items-center justify-between text-[10px] font-mono pt-2 mt-2 border-t transition-colors duration-300 ${
            isDarkNode ? 'text-white/60 border-white/10' : 'text-charcoal-muted border-border/60'
          }`}
        >
          <span>in: {data.inputPorts?.[0]?.dataType || 'any'}</span>
          <span>out: {data.outputPorts?.[0]?.dataType || 'any'}</span>
        </div>

        {/* Run Metrics Overlay */}
        {isSuccess && (
          <div className="mt-2 pt-1.5 border-t border-white/10 text-[10px] grid grid-cols-3 gap-1 text-center bg-white/5 p-1 rounded-lg">
            <div>
              <div className="text-white/60">In</div>
              <div className="font-semibold text-white">{data.rowCountIn ?? 0}</div>
            </div>
            <div>
              <div className="text-white/60">Out</div>
              <div className="font-semibold text-white">{data.rowCountOut ?? 0}</div>
            </div>
            <div>
              <div className="text-white/60">Rej</div>
              <div
                className={`font-semibold ${
                  (data.rejectedCount ?? 0) > 0 ? 'text-red-400' : 'text-white/60'
                }`}
              >
                {data.rejectedCount ?? 0}
              </div>
            </div>
          </div>
        )}

        {isFailed && (
          <div className="mt-2 pt-1.5 border-t border-border/60 text-[10px] grid grid-cols-3 gap-1 text-center bg-surface-2/60 p-1 rounded-lg">
            <div>
              <div className="text-charcoal-muted">In</div>
              <div className="font-semibold text-charcoal">{data.rowCountIn ?? 0}</div>
            </div>
            <div>
              <div className="text-charcoal-muted">Out</div>
              <div className="font-semibold text-charcoal">{data.rowCountOut ?? 0}</div>
            </div>
            <div>
              <div className="text-charcoal-muted">Rej</div>
              <div
                className={`font-semibold ${
                  (data.rejectedCount ?? 0) > 0 ? 'text-danger' : 'text-charcoal-muted'
                }`}
              >
                {data.rejectedCount ?? 0}
              </div>
            </div>
          </div>
        )}

        {/* Error message snippet if failed */}
        {isFailed && data.errorMessage && (
          <div className="mt-1.5 p-1 rounded bg-danger-bg text-danger text-[10px] truncate flex items-center gap-1">
            <AlertTriangle className="w-3 h-3 shrink-0" />
            <span className="truncate">{data.errorMessage}</span>
          </div>
        )}
      </div>

      <Handle
        type="source"
        position={sourcePosition || Position.Right}
        className={`w-2.5 h-2.5 border-2 border-white transition-colors duration-300 ${
          isRunning ? '!bg-black' : '!bg-forest'
        }`}
      />
    </motion.div>
  );
});

WorkflowNodeComponent.displayName = 'WorkflowNodeComponent';
