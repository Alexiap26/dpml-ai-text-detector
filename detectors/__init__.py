from .mock_detectors import MOCK_DETECTORS
from .local_detector import LocalHeuristicDetector

ALL_DETECTORS = list(MOCK_DETECTORS) + [LocalHeuristicDetector()]

def get_detector(name):
    for d in ALL_DETECTORS:
        if d.name == name:
            return d
    raise KeyError(f"Unknown detector: {name}")

def list_detectors():
    return [d.describe() for d in ALL_DETECTORS]
