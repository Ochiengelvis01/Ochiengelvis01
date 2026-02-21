from network_anomaly_detection.detector import StatisticalAnomalyDetector
from network_anomaly_detection.simulation import generate_network_flows


def test_detector_finds_some_anomalies():
    flows = generate_network_flows(total=400, anomaly_rate=0.15, seed=7)
    rows = [flow.__dict__ for flow in flows]

    detector = StatisticalAnomalyDetector(threshold=2.1)
    detector.fit(rows)
    metrics = detector.evaluate(rows)

    assert metrics["recall"] > 0.55
    assert metrics["precision"] > 0.45
