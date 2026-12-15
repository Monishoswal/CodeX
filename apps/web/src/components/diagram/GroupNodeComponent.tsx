import React, { memo } from 'react';
import { NodeProps, Node } from '@xyflow/react';
import { WorkflowGroupData } from './types';

export const GroupNodeComponent: React.FC<NodeProps<Node<WorkflowGroupData>>> = memo(({ data }) => {
  const phaseLabel = `PHASE ${String(data.phaseIndex).padStart(2, '0')}`;

  return (
    <div
      className="w-full h-full rounded-2xl border border-[#D5DDD3] bg-[#FFFEFA]/75 shadow-[0_2px_14px_rgba(23,76,60,0.04)] pointer-events-none select-none flex flex-col"
    >
      {/* Group Header */}
      <div className="px-4 py-3 border-b border-[#E5EAE2] bg-[#F4F6F1]/90 rounded-t-2xl flex items-center justify-between gap-2">
        <div className="min-w-0">
          <div className="flex items-center gap-2 mb-0.5">
            <span
              className="text-[9px] font-mono font-bold tracking-widest uppercase px-1.5 py-0.5 rounded text-white"
              style={{ backgroundColor: data.accentColor || '#174C3C' }}
            >
              {phaseLabel}
            </span>
            <h3 className="text-xs font-bold text-[#1E2923] tracking-tight truncate">
              {data.title}
            </h3>
          </div>
          <p className="text-[10px] text-[#5B6860] truncate">
            {data.subtitle}
          </p>
        </div>

        <span className="text-[10px] font-mono font-medium px-2 py-0.5 rounded-full bg-white border border-[#DCE3DA] text-[#3F4E45] shrink-0">
          {data.stepCount} {data.stepCount === 1 ? 'step' : 'steps'}
        </span>
      </div>
    </div>
  );
});

GroupNodeComponent.displayName = 'GroupNodeComponent';
