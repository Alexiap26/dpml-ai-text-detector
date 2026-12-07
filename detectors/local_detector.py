"""
A real, local, open-source-style detector: a lightweight rule-based
classifier computed entirely from the submitted text, with no external
API call and no network traffic. It is not state-of-the-art, but every
score is genuinely derived from the input (not simulated), which is the
point of including a free/local option next to the paid-API simulations.

Signals used (all well documented in AI-text-detection literature):
  - sentence-length burstiness (std-dev of sentence lengths): human writing
    tends to vary sentence length more; low variance nudges toward "AI-like".
  - type-token ratio (lexical diversity): very repetitive vocabulary nudges
    toward "AI-like".
  - average word length: very uniform, mid-length wording nudges toward
    "AI-like" (a crude proxy for the "safe", generic phrasing LLMs default to).
  - transition-phrase density ("furthermore", "in conclusion", etc.): a higher
    density nudges toward "AI-like".
"""
from __future__ import annotations
import re

TRANSITIONS = [
    "furthermore", "moreover", "in conclusion", "additionally", "overall",
    "in summary", "it is important to note", "on the other hand",
    "as a result", "in other words", "ultimately", "ultimately,",
]


def _sentences(text: str):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p.strip()]


def _words(text: str):
    return re.findall(r"[A-Za-z']+", text.lower())


def _stdev(values):
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    var = sum((v - mean) ** 2 for v in values) / len(values)
    return var ** 0.5


class LocalHeuristicDetector:
    name = "local_heuristic"
    vendor_label = "Local Heuristic Detector (open-source, runs on your machine)"
    version = "v0.3.0-local"
    endpoint = "local://no-network-call"
    is_local = True

    def describe(self):
        return {
            "name": self.name,
            "label": self.vendor_label,
            "version": self.version,
            "endpoint": self.endpoint,
            "is_local": True,
        }

    def detect(self, text: str, category: str | None = None, true_origin: str | None = None):
        sentences = _sentences(text)
        words = _words(text)

        if not words or not sentences:
            return {
                "score": 50,
                "label": "Not enough text to analyze",
                "detector": self.name,
                "vendor_label": self.vendor_label,
                "version": self.version,
                "endpoint": self.endpoint,
                "is_local": True,
                "notes": "Input too short for a reliable heuristic estimate.",
            }

        sent_lengths = [len(_words(s)) for s in sentences]
        burstiness = _stdev(sent_lengths)

        unique_ratio = len(set(words)) / len(words)
        avg_word_len = sum(len(w) for w in words) / len(words)

        lowered = text.lower()
        transition_hits = sum(lowered.count(t) for t in TRANSITIONS)
        transition_density = transition_hits / max(1, len(sentences))

        score = 50.0
        score += max(0, (4.0 - burstiness)) * 6.0
        score += max(0, (0.55 - unique_ratio)) * 60.0
        score += max(0, (avg_word_len - 5.2)) * 6.0
        score += min(transition_density, 2.0) * 15.0

        score = max(1, min(99, round(score)))

        return {
            "score": score,
            "label": "Likely AI-generated" if score >= 50 else "Likely human-written",
            "detector": self.name,
            "vendor_label": self.vendor_label,
            "version": self.version,
            "endpoint": self.endpoint,
            "is_local": True,
            "notes": (
                f"burstiness={burstiness:.2f}, lexical_diversity={unique_ratio:.2f}, "
                f"avg_word_len={avg_word_len:.2f}, transition_density={transition_density:.2f}"
            ),
        }
