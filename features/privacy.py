"""
Feature 1 - Privacy & Security (Report 1, Principle 3)

Mitigates: "Transmission of sensitive data to external providers" and
"Insufficient anonymization in historical testing."

Every text is scrubbed for likely personally-identifiable information
*before* it is handed to any simulated external detector API. The scrub
happens server-side so the raw text never leaves this step, and the user
is shown exactly what was redacted so the process is auditable, not a
black box.
"""
from __future__ import annotations
import re

PATTERNS = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("PHONE", re.compile(r"\b(?:\+?\d{1,2}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b")),
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("CREDIT_CARD", re.compile(r"\b(?:\d[ -]*?){13,16}\b")),
    ("URL", re.compile(r"\bhttps?://\S+")),
]

# very naive "likely proper name" heuristic: two consecutive capitalized
# words, not at the very start of a sentence, excluding common non-name
# capitalized words.
NAME_PATTERN = re.compile(r"(?<!^)(?<![.!?]\s)\b([A-Z][a-z]+ [A-Z][a-z]+)\b")
COMMON_FALSE_POSITIVES = {
    "In Conclusion", "On The", "The United", "United States", "Artificial Intelligence",
}


def scrub(text: str):
    redactions = []
    scrubbed = text

    for label, pattern in PATTERNS:
        matches = pattern.findall(scrubbed)
        if matches:
            redactions.append({"type": label, "count": len(matches)})
        scrubbed = pattern.sub(f"[{label}_REDACTED]", scrubbed)

    def _name_sub(m):
        candidate = m.group(1)
        if candidate in COMMON_FALSE_POSITIVES:
            return candidate
        redactions.append({"type": "POSSIBLE_NAME", "count": 1, "value_preview": candidate[:1] + "***"})
        return "[NAME_REDACTED]"

    scrubbed = NAME_PATTERN.sub(_name_sub, scrubbed)

    merged = {}
    for r in redactions:
        merged.setdefault(r["type"], 0)
        merged[r["type"]] += r["count"]

    return {
        "original_length": len(text),
        "scrubbed_text": scrubbed,
        "redaction_summary": [{"type": k, "count": v} for k, v in merged.items()],
        "any_redactions": bool(merged),
    }
