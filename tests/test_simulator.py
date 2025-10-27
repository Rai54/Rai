from callcenter import Agent, CallCenterSimulator


def test_simulation_handles_calls_without_abandonment():
    agents = [Agent(id=0, name="Alice"), Agent(id=1, name="Bob")]
    simulator = CallCenterSimulator(agents, seed=42)
    durations = [2.0 for _ in range(10)]
    report = simulator.run(horizon=60, call_rate=0.4, durations=durations)

    assert report.total_calls > 0
    assert report.answered_calls == report.total_calls
    assert report.abandoned_calls == 0
    assert report.average_wait >= 0
    for value in report.agent_utilization.values():
        assert 0 <= value <= 1


def test_simulation_with_abandonment():
    agents = [Agent(id=0, name="Solo", efficiency=0.8)]
    simulator = CallCenterSimulator(agents, abandonment_threshold=1.0, seed=1)
    durations = [5.0 for _ in range(20)]
    report = simulator.run(horizon=30, call_rate=2.0, durations=durations)

    assert report.abandoned_calls >= 0
    assert report.answered_calls <= report.total_calls
    assert report.total_calls >= report.answered_calls


def test_invalid_configuration():
    agents = [Agent(id=0, name="Test")]
    simulator = CallCenterSimulator(agents)

    try:
        simulator.run(horizon=0, call_rate=1.0)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for non-positive horizon")

    try:
        simulator.run(horizon=10, call_rate=-1.0)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for negative call rate")
