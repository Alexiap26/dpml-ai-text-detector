"""
Simulated third-party AI-text detectors.

These stand in for paid services (GPTZero, Copyleaks, Originality.ai, Sapling)
so the platform can be demoed without API keys or costs. Scores are generated
deterministically from the text (same input -> same output) but each detector
applies its own offset/noise, so results differ between "providers" the way
real competing products do. Category bias offsets intentionally reproduce the
documented literature biases from Report 1 (non-native / historical / highly
structured writing being over-flagged) so the fairness dashboard has something
real to measure.
"""
from __future__ import annotations
import hashlib

# Bias offsets applied on top of the base score when a text's style category
# is known (used by the fairness benchmark). Positive = pushed more "AI-like".
CATEGORY_BIAS = {
    "contemporary": 0,
    "nonnative": 16,
    "historical": 22,
    "neurodivergent": 11,
}


def _text_seed(text: str, salt: str) -> int:
    h = hashlib.sha256((salt + "::" + text).encode("utf-8")).hexdigest()
    return int(h[:8], 16)


class MockDetector:
    def __init__(self, name, vendor_label, version, endpoint, detector_offset, noise_span):
        self.name = name
        self.vendor_label = vendor_label
        self.version = version
        self.endpoint = endpoint
        self.is_local = False
        self.detector_offset = detector_offset
        self.noise_span = noise_span

    def describe(self):
        return {
            "name": self.name,
            "label": self.vendor_label,
            "version": self.version,
            "endpoint": self.endpoint,
            "is_local": self.is_local,
        }

    def detect(self, text: str, category: str | None = None, true_origin: str | None = None):
        seed = _text_seed(text, self.name)
        noise = (seed % self.noise_span) - (self.noise_span // 2)

        if true_origin == "ai":
            base = 68
        elif true_origin == "ai_humanized":
            base = 46
        else:
            base = 20

        bias = CATEGORY_BIAS.get(category, 0)
        score = base + bias + noise + self.detector_offset
        score = max(1, min(99, score))

        return {
            "score": score,
            "label": "Likely AI-generated" if score >= 50 else "Likely human-written",
            "detector": self.name,
            "vendor_label": self.vendor_label,
            "version": self.version,
            "endpoint": self.endpoint,
            "is_local": False,
            "notes": "Simulated response for demo purposes (no live API call made).",
        }


MOCK_DETECTORS = [
    MockDetector("gptzero_sim", "GPTZero (simulated)", "v2.7.3-sim", "api.gptzero.sim/v2/predict", detector_offset=2, noise_span=14),
    MockDetector("copyleaks_sim", "Copyleaks (simulated)", "v4.1.0-sim", "api.copyleaks.sim/v4/ai-detect", detector_offset=-4, noise_span=16),
    MockDetector("originality_sim", "Originality.ai (simulated)", "v1.9.2-sim", "api.originality.sim/v1/scan", detector_offset=6, noise_span=12),
    MockDetector("sapling_sim", "Sapling (simulated)", "v3.0.1-sim", "api.sapling.sim/v3/aidetect", detector_offset=-2, noise_span=18),
]
