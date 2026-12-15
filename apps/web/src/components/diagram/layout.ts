import dagre from 'dagre';
import { Node, Edge, Position } from '@xyflow/react';
import { WorkflowNodeData, WorkflowGroupData, TypedEdgeData } from './types';

const NODE_WIDTH = 288;
const NODE_HEIGHT = 200;

interface PhaseDefinition {
  id: string;
  title: string;
  subtitle: string;
  accentColor: string;
}

const PHASE_DEFINITIONS: PhaseDefinition[] = [
  {
    id: 'group-trigger-input',
    title: 'Trigger & Input',
    subtitle: 'How the flow starts & captures raw data',
    accentColor: '#174C3C',
  },
  {
    id: 'group-validation-safety',
    title: 'Validation & Safety',
    subtitle: 'Checks required fields, types & rules',
    accentColor: '#2563EB',
  },
  {
    id: 'group-core-processing',
    title: 'Core Processing',
    subtitle: 'Filters, enriches & computes domain logic',
    accentColor: '#7C3AED',
  },
  {
    id: 'group-storage-quality',
    title: 'Storage & Quality',
    subtitle: 'Verifies integrity & saves to database',
    accentColor: '#B45309',
  },
  {
    id: 'group-output-alerts',
    title: 'Output & Alerts',
    subtitle: 'Updates dashboard, reports & notifies user',
    accentColor: '#0F766E',
  },
];

function resolvePhaseIndex(node: Node<WorkflowNodeData>): number {
  const explicitGroup = (node.data.groupTitle || String(node.data.config?.group || '')).toLowerCase();
  if (explicitGroup.includes('trigger') || explicitGroup.includes('input')) return 0;
  if (explicitGroup.includes('valid') || explicitGroup.includes('safety')) return 1;
  if (explicitGroup.includes('core') || explicitGroup.includes('process') || explicitGroup.includes('logic')) return 2;
  if (explicitGroup.includes('storage') || explicitGroup.includes('quality') || explicitGroup.includes('persist')) return 3;
  if (explicitGroup.includes('output') || explicitGroup.includes('alert') || explicitGroup.includes('notif')) return 4;

  const cat = (node.data.category || '').toLowerCase();
  const type = (node.data.type || '').toLowerCase();
  if (type.includes('storage') || type.includes('persist')) return 3;
  if (cat === 'trigger' || cat === 'ingest') return 0;
  if (cat === 'validate') return 1;
  if (cat === 'transform' || cat === 'aggregate' || cat === 'branch') return 2;
  if (cat === 'quality') return 3;
  if (cat === 'output') return 4;
  return 2;
}

export function getGroupedLayoutedElements(
  rawNodes: Node<WorkflowNodeData>[],
  edges: Edge<TypedEdgeData>[]
): { nodes: Node<WorkflowNodeData | WorkflowGroupData>[]; edges: Edge<TypedEdgeData>[] } {
  const stepNodes = rawNodes.filter((n) => n.type !== 'workflowGroup');
  if (stepNodes.length === 0) {
    return { nodes: [], edges };
  }

  // Bucket step nodes into the 5 ordered phases while preserving their sequence
  const buckets: Node<WorkflowNodeData>[][] = PHASE_DEFINITIONS.map(() => []);
  stepNodes.forEach((node) => {
    const pIdx = resolvePhaseIndex(node);
    buckets[pIdx].push(node);
  });

  const COL_PADDING_X = 24;
  const HEADER_HEIGHT = 76;
  const BOTTOM_PADDING = 24;
  const ROW_GAP = 40;
  const SUB_COL_GAP = 64;
  const PHASE_GAP = 72;

  const groupNodes: Node<WorkflowGroupData>[] = [];
  const positionedSteps: Node<WorkflowNodeData>[] = [];

  let currentX = 0;
  let globalStepNumber = 1;
  let visiblePhaseNumber = 1;

  // Compute max height across all phases so group headers and baselines align cleanly
  interface PhaseLayoutInfo {
    phaseIdx: number;
    def: PhaseDefinition;
    bucket: Node<WorkflowNodeData>[];
    subCols: Node<WorkflowNodeData>[][];
    groupWidth: number;
    groupHeight: number;
  }

  const phaseLayouts: PhaseLayoutInfo[] = [];

  buckets.forEach((bucket, phaseIdx) => {
    if (bucket.length === 0) return;
    const def = PHASE_DEFINITIONS[phaseIdx];
    const bucketIds = new Set(bucket.map((n) => n.id));

    // Compute local topological depth within this phase
    const depthMap = new Map<string, number>();
    bucket.forEach((n) => depthMap.set(n.id, 0));

    for (let iter = 0; iter < bucket.length; iter++) {
      let changed = false;
      edges.forEach((e) => {
        if (bucketIds.has(e.source) && bucketIds.has(e.target) && e.source !== e.target) {
          const nextDepth = (depthMap.get(e.source) || 0) + 1;
          if (nextDepth > (depthMap.get(e.target) || 0)) {
            depthMap.set(e.target, nextDepth);
            changed = true;
          }
        }
      });
      if (!changed) break;
    }

    const maxDepth = Math.max(0, ...Array.from(depthMap.values()));
    const subCols: Node<WorkflowNodeData>[][] = Array.from({ length: maxDepth + 1 }, () => []);
    bucket.forEach((n) => {
      const d = depthMap.get(n.id) || 0;
      subCols[d].push(n);
    });

    const maxRows = Math.max(1, ...subCols.map((c) => c.length));
    const groupWidth =
      COL_PADDING_X * 2 +
      subCols.length * NODE_WIDTH +
      Math.max(0, subCols.length - 1) * SUB_COL_GAP;
    const groupHeight =
      HEADER_HEIGHT +
      maxRows * NODE_HEIGHT +
      Math.max(0, maxRows - 1) * ROW_GAP +
      BOTTOM_PADDING;

    phaseLayouts.push({ phaseIdx, def, bucket, subCols, groupWidth, groupHeight });
  });

  const maxGroupHeight = Math.max(320, ...phaseLayouts.map((p) => p.groupHeight));

  phaseLayouts.forEach(({ def, bucket, subCols, groupWidth }) => {
    groupNodes.push({
      id: def.id,
      type: 'workflowGroup',
      position: { x: currentX, y: 0 },
      draggable: false,
      selectable: false,
      focusable: false,
      zIndex: -1,
      style: { width: groupWidth, height: maxGroupHeight },
      data: {
        phaseIndex: visiblePhaseNumber,
        title: def.title,
        subtitle: def.subtitle,
        stepCount: bucket.length,
        accentColor: def.accentColor,
      },
    });

    const usableHeight = maxGroupHeight - HEADER_HEIGHT - BOTTOM_PADDING;

    subCols.forEach((colNodes, subColIdx) => {
      const colContentHeight =
        colNodes.length * NODE_HEIGHT + Math.max(0, colNodes.length - 1) * ROW_GAP;
      const startY = HEADER_HEIGHT + Math.max(0, (usableHeight - colContentHeight) / 2);
      const nodeX = currentX + COL_PADDING_X + subColIdx * (NODE_WIDTH + SUB_COL_GAP);

      colNodes.forEach((node, rowIdx) => {
        const nodeY = startY + rowIdx * (NODE_HEIGHT + ROW_GAP);
        positionedSteps.push({
          ...node,
          zIndex: 1,
          targetPosition: Position.Left,
          sourcePosition: Position.Right,
          position: { x: nodeX, y: nodeY },
          data: {
            ...node.data,
            stepNumber: globalStepNumber++,
            groupId: def.id,
            groupTitle: def.title,
          },
        });
      });
    });

    visiblePhaseNumber += 1;
    currentX += groupWidth + PHASE_GAP;
  });

  return {
    nodes: [...groupNodes, ...positionedSteps],
    edges,
  };
}

export function getLayoutedElements(
  nodes: Node<WorkflowNodeData>[],
  edges: Edge<TypedEdgeData>[],
  direction: 'LR' | 'TB' = 'LR'
): { nodes: Node<WorkflowNodeData>[]; edges: Edge<TypedEdgeData>[] } {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));

  dagreGraph.setGraph({
    rankdir: direction,
    nodesep: 40,
    ranksep: 70,
  });

  nodes.forEach((node) => {
    dagreGraph.setNode(node.id, { width: NODE_WIDTH, height: NODE_HEIGHT });
  });

  edges.forEach((edge) => {
    dagreGraph.setEdge(edge.source, edge.target);
  });

  dagre.layout(dagreGraph);

  const layoutedNodes: Node<WorkflowNodeData>[] = nodes.map((node) => {
    const nodeWithPosition = dagreGraph.node(node.id);
    return {
      ...node,
      targetPosition: direction === 'LR' ? Position.Left : Position.Top,
      sourcePosition: direction === 'LR' ? Position.Right : Position.Bottom,
      position: {
        x: nodeWithPosition.x - NODE_WIDTH / 2,
        y: nodeWithPosition.y - NODE_HEIGHT / 2,
      },
    };
  });

  return { nodes: layoutedNodes, edges };
}
