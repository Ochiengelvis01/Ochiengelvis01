"""Train starter anomaly detector using synthetic or provided CSV data."""

from __future__ import annotations

import argparse

from network_anomaly_detection.detector import StatisticalAnomalyDetector, read_csv_rows
from network_anomaly_detection.simulation import generate_network_flows, write_flows_csv


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=str, help="Existing CSV dataset path")
    parser.add_argument("--model-out", type=str, default="artifacts/model.json")
    parser.add_argument("--dataset-out", type=str, default="data/synthetic_flows.csv")
    parser.add_argument("--size", type=int, default=2000)
    parser.add_argument("--anomaly-rate", type=float, default=0.12)
    parser.add_argument("--threshold", type=float, default=2.2)
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.input:
        rows = read_csv_rows(args.input)
    else:
        flows = generate_network_flows(total=args.size, anomaly_rate=args.anomaly_rate)
        write_flows_csv(flows, args.dataset_out)
        rows = [flow.__dict__ for flow in flows]

    detector = StatisticalAnomalyDetector(threshold=args.threshold)
    detector.fit(rows)
    metrics = detector.evaluate(rows)
    model_file = detector.save(args.model_out)

    print(f"Saved model to {model_file}")
    for key, value in metrics.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
