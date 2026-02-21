"""Run predictions for each flow in a CSV file."""

from __future__ import annotations

import argparse

from network_anomaly_detection.detector import StatisticalAnomalyDetector, read_csv_rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=str, default="artifacts/model.json")
    parser.add_argument("--input", type=str, default="data/synthetic_flows.csv")
    parser.add_argument("--top", type=int, default=10, help="Show top-N suspicious rows")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    detector = StatisticalAnomalyDetector.load(args.model)
    rows = read_csv_rows(args.input)

    scored = []
    for idx, row in enumerate(rows):
        score = detector.score(row)
        scored.append((score, idx, int(row.get("label", 0))))

    scored.sort(reverse=True)
    print(f"Top {args.top} suspicious flows:")
    for score, idx, label in scored[: args.top]:
        print(f"row={idx} score={score:.3f} predicted=1 actual={label}")


if __name__ == "__main__":
    main()
