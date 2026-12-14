#!/usr/bin/env python3
"""Hypothetical resource and protection-lifetime models; no attack forecasts."""
from __future__ import annotations

import json
import math


def resource_scenario(logical_qubits: int, physical_per_logical: int,
                      serial_layers: int, seconds_per_layer: float) -> dict:
    """A teaching model omitting factories, routing, retries, and scheduling."""
    if min(logical_qubits, physical_per_logical, serial_layers) <= 0:
        raise ValueError("Counts must be positive")
    if not math.isfinite(seconds_per_layer) or seconds_per_layer <= 0:
        raise ValueError("Layer time must be finite and positive")
    return {"data_physical_qubits_only": logical_qubits * physical_per_logical,
            "serial_runtime_seconds_only": serial_layers * seconds_per_layer,
            "omitted": ["magic-state factories", "routing", "failure budget",
                        "classical control", "retries", "parallel scheduling"],
            "status": "hypothetical; not a cryptanalytic resource estimate"}


def planning_margin(protection_years: float, migration_years: float,
                    attack_horizon_years: float) -> float:
    """Positive margin means the scenario needs action before attack arrival."""
    values = (protection_years, migration_years, attack_horizon_years)
    if not all(math.isfinite(x) and x >= 0 for x in values):
        raise ValueError("Scenario durations must be finite and nonnegative")
    return protection_years + migration_years - attack_horizon_years


def example() -> dict:
    return {"scenario": resource_scenario(1200, 400, 90000000, 1e-6),
            "margin_years": planning_margin(10, 3, 8),
            "warning": "All inputs are hypothetical; no predicted Q-day or probability."}


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
