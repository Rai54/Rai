"""Simulation engine for the call center."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, Iterable, Iterator, List, Optional
import heapq
import random

from .entities import Agent, Call


@dataclass
class SimulationReport:
    """Summary data produced by a simulation run."""

    total_calls: int
    answered_calls: int
    average_wait: float
    abandoned_calls: int
    agent_utilization: dict[int, float]


class CallCenterSimulator:
    """A discrete-event simulator for a simple call center."""

    def __init__(
        self,
        agents: Iterable[Agent],
        call_duration_mean: float = 4.0,
        abandonment_threshold: float = 10.0,
        seed: Optional[int] = None,
    ) -> None:
        self.agents: List[Agent] = list(agents)
        if not self.agents:
            raise ValueError("At least one agent is required")
        if call_duration_mean <= 0:
            raise ValueError("call_duration_mean must be positive")
        if abandonment_threshold < 0:
            raise ValueError("abandonment_threshold cannot be negative")
        self.call_duration_mean = call_duration_mean
        self.abandonment_threshold = abandonment_threshold
        self.random = random.Random(seed)

    def _generate_calls(self, call_rate: float, duration_override: Optional[Iterable[float]], horizon: float) -> Iterator[Call]:
        call_id = 0
        arrival_time = 0.0
        durations = iter(duration_override) if duration_override is not None else None
        while arrival_time < horizon:
            if call_rate <= 0:
                break
            interarrival = self.random.expovariate(call_rate)
            arrival_time += interarrival
            if arrival_time >= horizon:
                break
            if durations is not None:
                duration = next(durations, None)
                if duration is None:
                    duration = self.random.expovariate(1 / self.call_duration_mean)
            else:
                duration = self.random.expovariate(1 / self.call_duration_mean)
            call = Call(id=call_id, arrival_time=arrival_time, duration=duration)
            call_id += 1
            yield call

    def run(
        self,
        horizon: float,
        call_rate: float,
        durations: Optional[Iterable[float]] = None,
    ) -> SimulationReport:
        """Run the simulation and return a summary report."""

        if horizon <= 0:
            raise ValueError("horizon must be positive")
        if call_rate < 0:
            raise ValueError("call_rate cannot be negative")

        waiting_queue: Deque[Call] = deque()
        events: List[tuple[float, int]] = []  # (time, agent_index)
        abandoned = 0
        answered = 0
        total_wait = 0.0

        for agent in self.agents:
            agent.available_at = 0.0
            agent.calls_handled.clear()

        calls = list(self._generate_calls(call_rate, durations, horizon))
        active_calls = iter(calls)
        pending_call: Optional[Call] = next(active_calls, None)
        current_time = 0.0

        while pending_call is not None or waiting_queue or events:
            next_available = events[0][0] if events else float("inf")
            next_arrival = pending_call.arrival_time if pending_call is not None else float("inf")
            current_time = min(next_available, next_arrival)

            while events and events[0][0] <= current_time:
                _, agent_index = heapq.heappop(events)
                agent = self.agents[agent_index]
                agent.available_at = current_time

                while waiting_queue:
                    call = waiting_queue[0]
                    if current_time - call.arrival_time > self.abandonment_threshold:
                        waiting_queue.popleft()
                        abandoned += 1
                        continue
                    call = waiting_queue.popleft()
                    finish_time = agent.assign_call(call, current_time)
                    heapq.heappush(events, (finish_time, agent_index))
                    answered += 1
                    total_wait += call.wait_time
                    break

            if pending_call is not None and pending_call.arrival_time <= current_time:
                available_agent_index = self._find_available_agent(current_time)
                if available_agent_index is not None:
                    agent = self.agents[available_agent_index]
                    finish_time = agent.assign_call(pending_call, current_time)
                    heapq.heappush(events, (finish_time, available_agent_index))
                    answered += 1
                    total_wait += pending_call.wait_time
                else:
                    waiting_queue.append(pending_call)
                pending_call = next(active_calls, None)

            if pending_call is None and events:
                current_time = events[0][0]

        total_calls = len(calls)
        average_wait = total_wait / answered if answered else 0.0
        agent_utilization: dict[int, float] = {}
        for agent in self.agents:
            total_busy = sum(
                call.service_duration
                for call in calls
                if call.handled_by == agent.id
            )
            agent_utilization[agent.id] = total_busy / horizon if horizon else 0.0

        abandoned += sum(
            1 for call in waiting_queue if (current_time - call.arrival_time) > self.abandonment_threshold
        )

        return SimulationReport(
            total_calls=total_calls,
            answered_calls=answered,
            average_wait=average_wait,
            abandoned_calls=abandoned,
            agent_utilization=agent_utilization,
        )

    def _find_available_agent(self, current_time: float) -> Optional[int]:
        for index, agent in enumerate(self.agents):
            if agent.is_free(current_time):
                return index
        return None

