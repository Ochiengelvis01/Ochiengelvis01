"""Network anomaly detection starter package."""

from .detector import StatisticalAnomalyDetector
from .simulation import generate_network_flows

__all__ = ["StatisticalAnomalyDetector", "generate_network_flows"]
