"""Utilities for generating synthetic network flow data."""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable


@dataclass
class NetworkFlow:
    """Simple network flow representation for starter experiments."""

    duration_seconds: float
    bytes_sent: int
    bytes_received: int
    packets_sent: int
    packets_received: int
    failed_logins: int
    label: int


def _normal_flow(rng: random.Random) -> NetworkFlow:
    duration = max(0.1, rng.gauss(4.5, 1.4))
    bytes_sent = max(100, int(rng.gauss(4500, 1500)))
    bytes_received = max(100, int(rng.gauss(5000, 1700)))
    packets_sent = max(5, int(rng.gauss(50, 18)))
    packets_received = max(5, int(rng.gauss(48, 20)))
    failed_logins = max(0, int(rng.gauss(0.2, 0.5)))
    return NetworkFlow(
        duration,
        bytes_sent,
        bytes_received,
        packets_sent,
        packets_received,
        failed_logins,
        0,
    )


def _anomalous_flow(rng: random.Random) -> NetworkFlow:
    mode = rng.choice(["data_exfiltration", "brute_force", "scan"])
    if mode == "data_exfiltration":
        return NetworkFlow(
            max(0.05, rng.gauss(2.2, 0.8)),
            max(15_000, int(rng.gauss(50_000, 15_000))),
            max(200, int(rng.gauss(1200, 500))),
            max(20, int(rng.gauss(160, 35))),
            max(5, int(rng.gauss(28, 15))),
            max(0, int(rng.gauss(0.5, 0.4))),
            1,
        )

    if mode == "brute_force":
        return NetworkFlow(
            max(0.05, rng.gauss(1.0, 0.5)),
            max(20, int(rng.gauss(800, 250))),
            max(20, int(rng.gauss(700, 250))),
            max(2, int(rng.gauss(20, 8))),
            max(2, int(rng.gauss(20, 8))),
            max(4, int(rng.gauss(15, 5))),
            1,
        )

    return NetworkFlow(
        max(0.02, rng.gauss(0.25, 0.1)),
        max(20, int(rng.gauss(300, 130))),
        max(20, int(rng.gauss(290, 130))),
        max(60, int(rng.gauss(220, 90))),
        max(60, int(rng.gauss(220, 90))),
        max(0, int(rng.gauss(0.1, 0.2))),
        1,
    )


def generate_network_flows(
    total: int = 1000,
    anomaly_rate: float = 0.1,
    seed: int = 42,
) -> list[NetworkFlow]:
    """Generate synthetic network flows with anomaly labels."""

    rng = random.Random(seed)
    anomaly_count = int(total * anomaly_rate)
    normal_count = total - anomaly_count

    flows = [_normal_flow(rng) for _ in range(normal_count)]
    flows.extend(_anomalous_flow(rng) for _ in range(anomaly_count))
    rng.shuffle(flows)
    return flows


def write_flows_csv(flows: Iterable[NetworkFlow], target_file: str | Path) -> Path:
    """Write generated flows into a CSV file."""

    target = Path(target_file)
    target.parent.mkdir(parents=True, exist_ok=True)
    records = [asdict(flow) for flow in flows]

    if not records:
        raise ValueError("No flows provided")

    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    return target
