"""
Feature 2 - Accountability & Human-in-the-Loop (Report 1, Principle 4)

Mitigates: "Over-reliance on automated metrics for disciplinary action" and
"Lack of recourse for misclassified authors."

Two parts:
  1. A mandatory disclaimer the user must actively acknowledge before any
     detection result is shown, stating the tool gives a probabilistic
     estimate, not proof, and must not be the sole basis for action.
  2. An "appeal report" that runs the same text through every detector and
     surfaces the disagreement between them (mean, spread, inconsistency
     flag) -- evidence an author can show an evaluator if a single tool
     flagged their genuine writing as AI-generated.
"""
from __future__ import annotations

DISCLAIMER_TEXT = (
    "This tool reports probabilistic estimates produced by automated pattern-matching "
    "systems. No AI-text detector -- including the ones simulated here -- can prove with "
    "certainty whether a text was written by a human or a machine. Detectors are known to "
    "misclassify non-native English writing, older/archaic writing, and highly structured or "
    "repetitive writing styles. A score from this tool must never be used as the sole basis "
    "for a disciplinary or academic-integrity decision. Any flagged result should be followed "
    "by a human, qualitative review, and the author should have the opportunity to respond "
    "before any action is taken."
)

INCONSISTENCY_THRESHOLD_STDDEV = 15.0


def _stdev(values):
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    var = sum((v - mean) ** 2 for v in values) / len(values)
    return var ** 0.5


def build_appeal_report(text_preview: str, detector_results: list):
    scores = [r["score"] for r in detector_results]
    mean_score = sum(scores) / len(scores)
    spread = _stdev(scores)
    high_inconsistency = spread >= INCONSISTENCY_THRESHOLD_STDDEV

    flagged_by = [r["vendor_label"] for r in detector_results if r["score"] >= 50]
    cleared_by = [r["vendor_label"] for r in detector_results if r["score"] < 50]

    if high_inconsistency and flagged_by and cleared_by:
        verdict = (
            "High inconsistency detected: detectors disagree on this text. This is strong "
            "grounds for an appeal -- a single flagged score should not be treated as reliable "
            "evidence when other tools, run on the exact same text, disagree."
        )
    elif high_inconsistency:
        verdict = (
            "Moderate-to-high disagreement between detectors on this text, even though the "
            "overall lean is consistent. The spread alone is worth disclosing to an evaluator."
        )
    else:
        verdict = (
            "Detectors are reasonably consistent on this text. Consistency does not guarantee "
            "correctness, but there is less immediate grounds for an inconsistency-based appeal."
        )

    return {
        "text_preview": text_preview,
        "detector_results": detector_results,
        "mean_score": round(mean_score, 1),
        "stddev": round(spread, 1),
        "high_inconsistency": high_inconsistency,
        "flagged_by": flagged_by,
        "cleared_by": cleared_by,
        "verdict": verdict,
        "disclaimer": DISCLAIMER_TEXT,
    }
