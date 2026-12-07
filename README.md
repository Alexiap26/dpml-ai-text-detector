# AI-Text Detector Comparison Platform

Demo build for Report 2 (DPML). Implements two ethical-AI mitigations identified in Report 1:

- **Privacy** (`features/privacy.py`): scrubs likely PII (emails, phone numbers, SSNs, URLs, names) from any text before it is handed to a detector.
- **Accountability** (`features/accountability.py`): gates the app behind a mandatory disclaimer and generates an "appeal report" showing scoring variance across detectors.

Detectors (`detectors/`) are four deterministic simulated provider APIs (GPTZero, Copyleaks, Originality.ai, Sapling) plus one real, local, rule-based heuristic detector that runs with no network calls.

## Run it

```
pip install -r requirements.txt
python app.py
```

Then open `http://localhost:5000`.
