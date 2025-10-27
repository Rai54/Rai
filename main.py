"""Command line interface for the call center simulator."""
from __future__ import annotations

import argparse
from dataclasses import asdict

from callcenter import Agent, CallCenterSimulator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a call center simulation")
    parser.add_argument("horizon", type=float, help="Length of the simulation window (minutes)")
    parser.add_argument("call_rate", type=float, help="Average number of calls per minute")
    parser.add_argument(
        "--agents",
        type=int,
        default=3,
        help="Number of agents working in the call center",
    )
    parser.add_argument(
        "--efficiency",
        type=float,
        default=1.0,
        help="Efficiency multiplier for all agents (1.0 is baseline)",
    )
    parser.add_argument(
        "--mean-duration",
        type=float,
        default=4.0,
        help="Mean call duration in minutes",
    )
    parser.add_argument(
        "--abandonment",
        type=float,
        default=10.0,
        help="Time threshold before callers abandon the queue",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    agents = [Agent(id=i, name=f"Agent {i+1}", efficiency=args.efficiency) for i in range(args.agents)]
    simulator = CallCenterSimulator(
        agents,
        call_duration_mean=args.mean_duration,
        abandonment_threshold=args.abandonment,
        seed=args.seed,
    )
    report = simulator.run(horizon=args.horizon, call_rate=args.call_rate)

    for key, value in asdict(report).items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
