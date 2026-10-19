import pytest
from engine.builder.schemas import (
    WorkflowDefinition,
    WorkflowEdge,
    WorkflowNode,
    WorkflowNodeType,
    WorkflowStep,
)


def test_workflow_execution_graph_structure():
    """Verifies that workflows can be modeled as typed execution graphs with nodes and edges."""
    nodes = [
        WorkflowNode(
            node_id="trigger_checkin",
            label="User Daily Check-In",
            node_type=WorkflowNodeType.TRIGGER,
            description="User clicks check-in button for habit",
            inputs={"habit_id": "integer", "user_id": "string"},
            outputs={"timestamp": "datetime"},
            implemented_by="POST /api/habits/{id}/checkin",
        ),
        WorkflowNode(
            node_id="action_record_completion",
            label="Record Completion",
            node_type=WorkflowNodeType.ACTION,
            description="Inserts check-in record in database",
            inputs={"habit_id": "integer", "timestamp": "datetime"},
            outputs={"check_in_id": "integer", "consecutive_days": "integer"},
            implemented_by="backend.services.record_checkin",
        ),
        WorkflowNode(
            node_id="decision_streak_check",
            label="Check Consecutive Days",
            node_type=WorkflowNodeType.DECISION,
            description="Determines if yesterday was completed",
            inputs={"consecutive_days": "integer"},
            outputs={"streak_incremented": "boolean"},
            implemented_by="backend.services.evaluate_streak",
        ),
        WorkflowNode(
            node_id="output_badge_awarded",
            label="Award Milestone Badge",
            node_type=WorkflowNodeType.OUTPUT,
            description="Notifies user of streak achievement",
            inputs={"streak_count": "integer"},
            outputs={"notification_sent": "boolean"},
            implemented_by="POST /api/notifications/badge",
        ),
    ]

    edges = [
        WorkflowEdge(from_node="trigger_checkin", to_node="action_record_completion"),
        WorkflowEdge(from_node="action_record_completion", to_node="decision_streak_check"),
        WorkflowEdge(
            from_node="decision_streak_check",
            to_node="output_badge_awarded",
            condition="streak_count >= 7",
        ),
    ]

    steps = [
        WorkflowStep(step_id="s1", label="Initiate Check-In", action="click_checkin"),
        WorkflowStep(step_id="s2", label="Verify Streak", action="compute_streak"),
    ]

    wf = WorkflowDefinition(
        id="wf_daily_habit_momentum",
        name="Habit Check-In & Streak Calculation",
        description="End-to-end habit completion, database write, and badge milestone awards",
        trigger="daily_check_in_event",
        steps=steps,
        nodes=nodes,
        edges=edges,
    )

    assert wf.id == "wf_daily_habit_momentum"
    assert len(wf.nodes) == 4
    assert len(wf.edges) == 3
    assert wf.nodes[0].node_type == WorkflowNodeType.TRIGGER
    assert wf.nodes[0].implemented_by == "POST /api/habits/{id}/checkin"
    assert wf.edges[2].condition == "streak_count >= 7"


def test_workflow_execution_graph_validation():
    """Verifies graph edge integrity: every edge references valid node IDs."""
    nodes = [
        WorkflowNode(node_id="n1", label="Start", node_type=WorkflowNodeType.TRIGGER),
        WorkflowNode(node_id="n2", label="Process", node_type=WorkflowNodeType.ACTION),
    ]
    edges = [
        WorkflowEdge(from_node="n1", to_node="n2"),
    ]
    wf = WorkflowDefinition(
        id="wf_valid",
        name="Valid Pipeline",
        description="Valid linear flow",
        trigger="start",
        nodes=nodes,
        edges=edges,
    )

    node_ids = {n.node_id for n in wf.nodes}
    for edge in wf.edges:
        assert edge.from_node in node_ids, f"Edge from_node '{edge.from_node}' not in nodes"
        assert edge.to_node in node_ids, f"Edge to_node '{edge.to_node}' not in nodes"
