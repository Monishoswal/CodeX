import React, { memo, useState } from 'react';
import {
  BaseEdge,
  EdgeLabelRenderer,
  EdgeProps,
  getBezierPath,
  Edge,
} from '@xyflow/react';
import { TypedEdgeData } from './types';

export const TypedEdgeComponent: React.FC<EdgeProps<Edge<TypedEdgeData>>> = memo(
  ({
    id,
    sourceX,
    sourceY,
    targetX,
    targetY,
    sourcePosition,
    targetPosition,
    data,
    markerEnd,
  }) => {
    const [isHovered, setIsHovered] = useState(false);

    const [edgePath, labelX, labelY] = getBezierPath({
      sourceX,
      sourceY,
      sourcePosition,
      targetX,
      targetY,
      targetPosition,
    });

    const dataType = data?.dataType || 'table';
    const rowCount = data?.rowCount;
    const isExecuting = Boolean(data?.isExecuting);
    const isTraversed = typeof rowCount === 'number' || Boolean(data?.isTraversed);
    const isRejectionBranch =
      dataType === 'rejected' ||
      dataType === 'unmatched' ||
      (data?.schemaDetails || '').toLowerCase().includes('rejected');

    return (
      <>
        <BaseEdge
          id={id}
          path={edgePath}
          markerEnd={markerEnd}
          style={{
            stroke: isExecuting
              ? '#000000'
              : isRejectionBranch
                ? '#D97706'
                : isTraversed
                  ? '#000000'
                  : isHovered
                    ? '#174C3C'
                    : '#52525B',
            strokeWidth: isExecuting ? 3 : isTraversed ? 2.5 : isHovered ? 2.5 : 2,
            strokeDasharray: isExecuting ? '5 4' : isRejectionBranch ? '6 4' : undefined,
            transition: 'stroke 0.2s, stroke-width 0.2s',
          }}
        />

        {isExecuting && (
          <g pointerEvents="none">
            {/* Soft subtle halo */}
            <circle r="7" fill="#000000" opacity="0.15">
              <animateMotion dur="0.8s" repeatCount="indefinite" path={edgePath} />
            </circle>
            {/* Solid crisp black dot */}
            <circle r="4.5" fill="#000000">
              <animateMotion dur="0.8s" repeatCount="indefinite" path={edgePath} />
            </circle>
          </g>
        )}

        <EdgeLabelRenderer>
          <div
            style={{
              position: 'absolute',
              transform: `translate(-50%, -50%) translate(${labelX}px,${labelY}px)`,
              pointerEvents: 'all',
            }}
            className="flex flex-col items-center cursor-pointer select-none"
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
          >
            <div
              className={`px-1.5 py-0.5 rounded text-[9px] font-mono border transition-all shadow-subtle ${
                isHovered
                  ? 'bg-forest text-ivory border-forest'
                  : 'bg-card text-charcoal-muted border-border'
              }`}
            >
              {dataType}
              {typeof rowCount === 'number' && (
                <span className="ml-1 text-forest font-semibold">
                  ({rowCount}r)
                </span>
              )}
            </div>

            {/* Hover Schema Tooltip */}
            {isHovered && data?.schemaDetails && (
              <div className="absolute top-6 left-1/2 -translate-x-1/2 z-50 p-2 rounded bg-charcoal text-ivory text-[10px] font-mono shadow-lg whitespace-nowrap">
                {data.schemaDetails}
              </div>
            )}
          </div>
        </EdgeLabelRenderer>
      </>
    );
  }
);

TypedEdgeComponent.displayName = 'TypedEdgeComponent';
