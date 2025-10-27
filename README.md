# Callcenter Simulator

This project provides a lightweight discrete-event simulation for a small call center. It allows you to explore agent utilization, caller wait times, and abandonment rates with configurable parameters.

## Features
- Configurable number of agents with different efficiency levels.
- Random call arrival and duration generation using exponential distributions.
- Queue management with abandonment threshold modeling.
- Command line interface for running simulations and printing summary statistics.
- Easily extensible Python package with unit tests.

## Installation
Create a virtual environment and install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage
Run a simulation for a 4 hour window (240 minutes) with a call rate of 0.5 calls per minute:

```bash
python main.py 240 0.5 --agents 5 --efficiency 1.1 --mean-duration 5 --abandonment 8
```

The output displays aggregated statistics, for example:

```
Total Calls: 132
Answered Calls: 120
Average Wait: 1.78
Abandoned Calls: 12
Agent Utilization: {0: 0.42, 1: 0.39, 2: 0.41, 3: 0.37, 4: 0.38}
```

## Running tests

```bash
pytest
```

## License

This project is released under the MIT License.
