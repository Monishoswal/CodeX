from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel, Field


class AgentEventType(str, Enum):
    AGENT_STARTED = "agent_started"
    AGENT_WORKING = "agent_working"
    AGENT_COMPLETED = "agent_completed"
    AGENT_FAILED = "agent_failed"
    AGENT_SKIPPED = "agent_skipped"
    ARTIFACT_PRODUCED = "artifact_produced"
    RATE_LIMIT_WAIT = "rate_limit_wait"
    VERIFICATION_PROGRESS = "verification_progress"


class AgentEvent(BaseModel):
    event_type: AgentEventType
    agent_role: str
    project_id: str
    message: str
    payload: Dict[str, Any] = Field(default_factory=dict)
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AgentEventBus:
    """Thread-safe in-memory event bus with subscriber callbacks for UI streaming."""

    def __init__(self) -> None:
        self._subscribers: List[Callable[[AgentEvent], None]] = []

        self._history: List[AgentEvent] = []

    def subscribe(self, callback: Callable[[AgentEvent], None]) -> None:
        """Registers a callback to receive streamed agent events."""
        self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[AgentEvent], None]) -> None:
        """Removes a registered subscriber callback."""
        if callback in self._subscribers:
            self._subscribers.remove(callback)

    def publish(self, event: AgentEvent) -> None:
        """Publishes an event to all active subscribers and appends to local history."""
        self._history.append(event)
        for cb in list(self._subscribers):
            try:
                cb(event)
            except Exception:
                pass

    def get_events(self, project_id: Optional[str] = None) -> List[AgentEvent]:
        """Returns recorded events, optionally filtered by project_id."""
        if project_id:
            return [e for e in self._history if e.project_id == project_id]
        return list(self._history)

    def clear(self) -> None:
        """Clears all subscribers and history."""
        self._subscribers.clear()
        self._history.clear()


# Global event bus singleton for live agent streaming
agent_event_bus = AgentEventBus()
