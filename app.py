"""
AI-Text Detector Comparison Platform -- minimal demo app for Report 2.

Implements two ethical-AI mitigations from Report 1 as real, working features:
  1. Privacy  (features/privacy.py)      -- PII scrubbing before any text is
                                             handed to a (simulated) detector API.
  2. Accountability (features/accountability.py) -- mandatory disclaimer gate
                                             + appeal report generator.

Detectors (detectors/) are a mix of deterministic simulated third-party APIs
and one real local heuristic detector -- no network calls, no API keys needed.
"""
from __future__ import annotations
import json
import os
import time
import uuid

from flask import Flask, jsonify, render_template, request, session

from detectors import ALL_DETECTORS, list_detectors
from features import privacy, accountability

app = Flask(__name__)
app.secret_key = "demo-secret-key-not-for-production"

LOG_PATH = os.path.join(os.path.dirname(__file__), "logs", "evaluation_log.jsonl")


def _log_evaluation(entry: dict):
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


@app.route("/")
def index():
    return render_template("index.html", disclaimer=accountability.DISCLAIMER_TEXT)


@app.route("/api/detectors")
def api_detectors():
    return jsonify(list_detectors())


@app.route("/api/acknowledge", methods=["POST"])
def api_acknowledge():
    session["ack_disclaimer"] = True
    return jsonify({"ok": True})


@app.route("/api/detect", methods=["POST"])
def api_detect():
    if not session.get("ack_disclaimer"):
        return jsonify({
            "error": "disclaimer_not_acknowledged",
            "message": "You must acknowledge the disclaimer before running a detection.",
            "disclaimer": accountability.DISCLAIMER_TEXT,
        }), 403

    data = request.get_json(force=True) or {}
    raw_text = (data.get("text") or "").strip()
    if not raw_text:
        return jsonify({"error": "empty_text"}), 400

    scrub_result = privacy.scrub(raw_text)
    scrubbed_text = scrub_result["scrubbed_text"]

    results = []
    for detector in ALL_DETECTORS:
        result = detector.detect(scrubbed_text)
        results.append(result)
        _log_evaluation({
            "eval_id": str(uuid.uuid4()),
            "timestamp": time.time(),
            "detector": result["detector"],
            "version": result["version"],
            "endpoint": result["endpoint"],
            "score": result["score"],
            "text_length": len(raw_text),
            "redactions_applied": scrub_result["redaction_summary"],
        })

    return jsonify({
        "privacy": {
            "redaction_summary": scrub_result["redaction_summary"],
            "any_redactions": scrub_result["any_redactions"],
            "scrubbed_text": scrubbed_text,
        },
        "results": results,
    })


@app.route("/api/appeal_report", methods=["POST"])
def api_appeal_report():
    if not session.get("ack_disclaimer"):
        return jsonify({"error": "disclaimer_not_acknowledged"}), 403

    data = request.get_json(force=True) or {}
    raw_text = (data.get("text") or "").strip()
    if not raw_text:
        return jsonify({"error": "empty_text"}), 400

    scrub_result = privacy.scrub(raw_text)
    scrubbed_text = scrub_result["scrubbed_text"]

    results = [detector.detect(scrubbed_text) for detector in ALL_DETECTORS]
    preview = raw_text[:160] + ("..." if len(raw_text) > 160 else "")
    report = accountability.build_appeal_report(preview, results)
    report["privacy_note"] = (
        f"{len(scrub_result['redaction_summary'])} redaction type(s) applied before analysis."
        if scrub_result["any_redactions"] else
        "No personally identifiable information detected in the submitted text."
    )
    return jsonify(report)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
