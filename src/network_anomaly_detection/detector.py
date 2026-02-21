"""Simple statistical anomaly detector baseline."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, pstdev

FEATURES = [
    "duration_seconds",
    "bytes_sent",
    "bytes_received",
    "packets_sent",
    "packets_received",
    "failed_logins",
]


@dataclass
class FeatureStats:
    mean: float
    std: float


class StatisticalAnomalyDetector:
    """Flags anomalies based on average absolute z-score across features."""

    def __init__(self, threshold: float = 2.2) -> None:
        self.threshold = threshold
        self.stats: dict[str, FeatureStats] = {}

    def fit(self, rows: list[dict[str, float]]) -> None:
        if not rows:
            raise ValueError("rows must not be empty")

        self.stats = {}
        for feature in FEATURES:
            values = [float(row[feature]) for row in rows]
            spread = pstdev(values)
            self.stats[feature] = FeatureStats(
                mean=mean(values),
                std=spread if spread > 1e-9 else 1.0,
            )

    def score(self, row: dict[str, float]) -> float:
        if not self.stats:
            raise RuntimeError("Model has not been fit")

        z_values = []
        for feature, stats in self.stats.items():
            value = float(row[feature])
            z_values.append(abs((value - stats.mean) / stats.std))

        return sum(z_values) / math.sqrt(len(z_values))

    def predict(self, row: dict[str, float]) -> int:
        return int(self.score(row) >= self.threshold)

    def evaluate(self, rows: list[dict[str, float]], label_key: str = "label") -> dict[str, float]:
        tp = fp = tn = fn = 0
        for row in rows:
            pred = self.predict(row)
            actual = int(row[label_key])
            if pred == 1 and actual == 1:
                tp += 1
            elif pred == 1 and actual == 0:
                fp += 1
            elif pred == 0 and actual == 0:
                tn += 1
            else:
                fn += 1

        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        accuracy = (tp + tn) / (tp + tn + fp + fn)

        return {
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "tp": tp,
            "tn": tn,
            "fp": fp,
            "fn": fn,
        }

    def save(self, file_path: str | Path) -> Path:
        payload = {
            "threshold": self.threshold,
            "stats": {key: {"mean": value.mean, "std": value.std} for key, value in self.stats.items()},
        }
        target = Path(file_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return target

    @classmethod
    def load(cls, file_path: str | Path) -> "StatisticalAnomalyDetector":
        payload = json.loads(Path(file_path).read_text(encoding="utf-8"))
        detector = cls(threshold=payload["threshold"])
        detector.stats = {key: FeatureStats(**value) for key, value in payload["stats"].items()}
        return detector


def read_csv_rows(file_path: str | Path) -> list[dict[str, float]]:
    with Path(file_path).open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            rows.append({key: float(value) for key, value in row.items()})
        return rows
