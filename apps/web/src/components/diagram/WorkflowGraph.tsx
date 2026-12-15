import React, { useMemo, useCallback, useEffect, useRef, useState } from 'react';
import {
  ReactFlow,
  Controls,
  MiniMap,
  Background,
  BackgroundVariant,
  Panel,
  Node,
  Edge,
  useNodesState,
  useEdgesState,
  useReactFlow,
  NodeMouseHandler,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';

import { WorkflowNodeComponent } from './WorkflowNodeComponent';
import { GroupNodeComponent } from './GroupNodeComponent';
import { TypedEdgeComponent } from './TypedEdgeComponent';
import { WorkflowNodeData, WorkflowGroupData, TypedEdgeData } from './types';
import { getGroupedLayoutedElements } from './layout';

interface WorkflowGraphProps {
  initialNodes: Node<WorkflowNodeData>[];
  initialEdges: Edge<TypedEdgeData>[];
  onSelectNode: (data: WorkflowNodeData | null) => void;
  selectedNodeId?: string | null;
  isRunning?: boolean;
}

const WorkflowCameraController: React.FC<{
  nodes: Node<WorkflowNodeData | WorkflowGroupData>[];
  isRunning?: boolean;
}> = ({ nodes, isRunning }) => {
  const { setCenter, fitView } = useReactFlow();
  const lastFocusedIdRef = useRef<string | null>(null);
  const wasRunningRef = useRef<boolean>(false);

  useEffect(() => {
    if (!isRunning) return;
    const runningNode = nodes.find(
      (n) => n.type !== 'workflowGroup' && (n.data as WorkflowNodeData)?.status === 'running'
    );
    if (runningNode && runningNode.id !== lastFocusedIdRef.current) {
      lastFocusedIdRef.current = runningNode.id;
      const centerX = runningNode.position.x + 144;
      const centerY = runningNode.position.y + 100;
      setCenter(centerX, centerY, { zoom: 0.92, duration: 500 });
    }
  }, [nodes, isRunning, setCenter]);

  useEffect(() => {
    if (isRunning) {
      wasRunningRef.current = true;
      return;
    }
    if (wasRunningRef.current) {
      wasRunningRef.current = false;
      lastFocusedIdRef.current = null;
      const timer = setTimeout(() => {
        fitView({ padding: 0.12, duration: 750 });
      }, 350);
      return () => clearTimeout(timer);
    }
  }, [isRunning, fitView]);

  return null;
};

const PhaseQuickJumpBar: React.FC<{
  nodes: Node<WorkflowNodeData | WorkflowGroupData>[];
}> = ({ nodes }) => {
  const { fitView, fitBounds } = useReactFlow();
  const [activePhaseId, setActivePhaseId] = useState<string>('all');

  const groupNodes = useMemo(
    () => nodes.filter((n) => n.type === 'workflowGroup') as Node<WorkflowGroupData>[],
    [nodes]
  );

  if (groupNodes.length === 0) return null;

  const handleSelectPhase = (id: string) => {
    setActivePhaseId(id);
    if (id === 'all') {
      fitView({ padding: 0.1, duration: 600 });
      return;
    }
    const target = groupNodes.find((g) => g.id === id);
    if (!target) return;
    const width = Number(target.style?.width || 420);
    const height = Number(target.style?.height || 520);
    fitBounds(
      {
        x: target.position.x - 20,
        y: target.position.y - 20,
        width: width + 40,
        height: height + 40,
      },
      { duration: 550, padding: 0.08 }
    );
  };

  return (
    <Panel position="top-left" className="!m-3">
      <div className="flex flex-wrap items-center gap-1.5 bg-[#FFFEFA]/95 backdrop-blur-sm border border-[#DCE3DA] rounded-xl p-1.5 shadow-sm">
        <button
          type="button"
          onClick={() => handleSelectPhase('all')}
          className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold transition-all ${
            activePhaseId === 'all'
              ? 'bg-[#174C3C] text-white shadow-sm'
              : 'text-[#3F4E45] hover:bg-[#EEF2EC]'
          }`}
        >
          All Phases
        </button>
        {groupNodes.map((g) => (
          <button
            key={g.id}
            type="button"
            onClick={() => handleSelectPhase(g.id)}
            className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition-all flex items-center gap-1.5 ${
              activePhaseId === g.id
                ? 'bg-[#174C3C] text-white shadow-sm'
                : 'text-[#3F4E45] hover:bg-[#EEF2EC]'
            }`}
          >
            <span
              className="w-2 h-2 rounded-full shrink-0"
              style={{ backgroundColor: activePhaseId === g.id ? '#FFFFFF' : g.data.accentColor }}
            />
            <span>
              {String(g.data.phaseIndex).padStart(2, '0')} {g.data.title}
            </span>
          </button>
        ))}
      </div>
    </Panel>
  );
};

export const WorkflowGraph: React.FC<WorkflowGraphProps> = ({
  initialNodes,
  initialEdges,
  onSelectNode,
  selectedNodeId,
  isRunning = false,
}) => {
  const nodeTypes = useMemo(
    () => ({
      workflowNode: WorkflowNodeComponent,
      workflowGroup: GroupNodeComponent,
    }),
    []
  );
  const edgeTypes = useMemo(() => ({ typedEdge: TypedEdgeComponent }), []);

  // Compute grouped layouted nodes and edges
  const { nodes: layoutedNodes, edges: layoutedEdges } = useMemo(() => {
    return getGroupedLayoutedElements(initialNodes, initialEdges);
  }, [initialNodes, initialEdges]);

  // Synchronize selected state into step nodes
  const nodesWithSelection = useMemo(() => {
    return layoutedNodes.map((n) => ({
      ...n,
      selected: n.type !== 'workflowGroup' && n.id === selectedNodeId,
    }));
  }, [layoutedNodes, selectedNodeId]);

  const [nodes, setNodes, onNodesChange] = useNodesState<Node<WorkflowNodeData | WorkflowGroupData>>(nodesWithSelection);
  const [edges, setEdges, onEdgesChange] = useEdgesState(layoutedEdges);

  useEffect(() => {
    setNodes(nodesWithSelection);
  }, [nodesWithSelection, setNodes]);

  useEffect(() => {
    setEdges(layoutedEdges);
  }, [layoutedEdges, setEdges]);

  const onNodeClick: NodeMouseHandler = useCallback(
    (_, node) => {
      if (node.type === 'workflowGroup') return;
      onSelectNode(node.data as unknown as WorkflowNodeData);
    },
    [onSelectNode]
  );

  const onPaneClick = useCallback(() => {
    onSelectNode(null);
  }, [onSelectNode]);

  return (
    <div className="w-full h-full relative bg-[#F7F5EF]">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        edgeTypes={edgeTypes}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClick}
        onPaneClick={onPaneClick}
        fitView
        fitViewOptions={{ padding: 0.12 }}
        minZoom={0.12}
        maxZoom={1.5}
        defaultEdgeOptions={{ type: 'typedEdge' }}
      >
        <Background variant={BackgroundVariant.Dots} gap={16} size={1} color="#CBD7CE" />
        <PhaseQuickJumpBar nodes={nodes} />
        <WorkflowCameraController nodes={nodes} isRunning={isRunning} />
        <Controls
          className="!bg-[#FFFEFA] !border !border-[#E3E5DD] !rounded-lg !shadow-sm !overflow-hidden"
          showInteractive={false}
        />
        <MiniMap
          nodeStrokeColor="#174C3C"
          nodeColor="#E4E8DF"
          nodeBorderRadius={4}
          className="!bg-[#FFFEFA] !border !border-[#E3E5DD] !rounded-lg !shadow-sm"
          zoomable
          pannable
        />
      </ReactFlow>
    </div>
  );
};
