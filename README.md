# Network Anomaly Detection Starter

This repository now includes a starter project for building a **network anomaly detection system**.

## What is included

- Synthetic network traffic generator with normal + attack-like patterns.
- Baseline statistical detector that uses z-score behavior across flow features.
- Training script that can:
  - generate a synthetic dataset
  - train and serialize a model
  - print baseline metrics
- Detection script to rank suspicious flows from a CSV file.
- A small automated test for baseline quality.

## Project structure

```text
.
├── data/
├── scripts/
│   ├── detect.py
│   └── train.py
├── src/network_anomaly_detection/
│   ├── detector.py
│   └── simulation.py
└── tests/test_detector.py
```

## Quickstart

### 1) Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2) Install project (editable)

```bash
pip install -e .
```

### 3) Train a baseline model on synthetic data

```bash
python scripts/train.py --size 2500 --anomaly-rate 0.12 --threshold 2.2
```

This produces:
- `data/synthetic_flows.csv`
- `artifacts/model.json`

### 4) Inspect most suspicious flows

```bash
python scripts/detect.py --top 15
```

## Next steps

- Replace synthetic data with exported NetFlow/Zeek/pcap-derived features.
- Add train/validation split and threshold tuning.
- Add richer feature engineering (time windows, host profiles, protocol breakdowns).
- Upgrade model from baseline z-score approach to Isolation Forest, Autoencoder, or sequence models.
