"""Domain entities for the call center simulator."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(slots=True)
class Call:
    """A call waiting to be handled by an agent."""

    id: int
    arrival_time: float
    duration: float
    wait_time: float = 0.0
    handled_by: Optional[int] = None
    service_duration: float = 0.0

    def start(self, agent_id: int, current_time: float, service_duration: float) -> None:
        """Mark the call as being handled by the given agent."""
        self.handled_by = agent_id
        self.wait_time = max(current_time - self.arrival_time, 0.0)
        self.service_duration = service_duration

    @property
    def end_time(self) -> float:
        """Return the time at which the call finishes once started."""
        return self.arrival_time + self.wait_time + self.service_duration


@dataclass(slots=True)
class Agent:
    """A call center agent."""

    id: int
    name: str
    efficiency: float = 1.0
    available_at: float = 0.0
    calls_handled: list[int] = field(default_factory=list)

    def assign_call(self, call: Call, current_time: float) -> float:
        """Assign a call to the agent and return when the agent will be free."""
        service_duration = max(call.duration * (1.0 / self.efficiency), 0.0)
        call.start(self.id, current_time, service_duration)
        self.available_at = current_time + service_duration
        self.calls_handled.append(call.id)
        return self.available_at

    def is_free(self, current_time: float) -> bool:
        """Return whether the agent is available at the given time."""
        return current_time >= self.available_at

