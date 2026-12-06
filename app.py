"""The Vault CMS — Flask application for Cloud Run."""
from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request
from google import genai

from utils.config import resolve_gemini_key
from utils.ingestion import CurriculumIngestor, IngestionError
from utils.orchestrator import UniverseOrchestrator, get_domain_choices

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024  # JSON requests: 1 MiB


def json_error(message: str, status: int = 400):
    return jsonify(error=message), status


def get_gemini_key() -> str:
    key = resolve_gemini_key()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured for this service.")
    return key


@app.get("/")
def index():
    return render_template("index.html", domains=get_domain_choices())


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/api/ingest")
def ingest():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    url = (data.get("url") or "").strip()

    try:
        ingestor = CurriculumIngestor()
        if url:
            payload, urls = ingestor.smart_crawl(url)
            return jsonify(payload=payload, urls=urls)
        if not text:
            return json_error("Enter curriculum text or a URL.")
        return jsonify(payload=ingestor.normalize_text(text), urls=[])
    except IngestionError as exc:
        return json_error(str(exc))


@app.post("/api/orchestrate")
def orchestrate():
    data = request.get_json(silent=True) or {}
    curriculum = (data.get("curriculum") or "").strip()
    if not curriculum:
        return json_error("Ingest curriculum before generating pitches.")

    try:
        orchestrator = UniverseOrchestrator(api_key=get_gemini_key())
        result = orchestrator.audition_metaphors(
            raw_curriculum=curriculum[:4000],
            domain_choice=data.get("domain"),
        )
        return jsonify(pitches=result.to_list_dicts())
    except Exception as exc:
        app.logger.exception("Pitch generation failed")
        return json_error(str(exc), 502)


@app.post("/api/produce")
def produce():
    data = request.get_json(silent=True) or {}
    curriculum = (data.get("curriculum") or "").strip()
    topic = (data.get("topic") or "Curriculum topic").strip()
    pitch = data.get("pitch") or {}

    if not curriculum:
        return json_error("Ingest curriculum before generating production content.")

    prompt = f"""
You are an educational video scriptwriter and assessment designer.
Create a roughly 90-second video script, followed by exactly four
multiple-choice questions: two pre-video baseline questions and two
post-video conceptual questions. Give each question four options, its
correct answer, and a short explanation.

Topic: {topic}
Selected story premise: {pitch}

Curriculum:
{curriculum[:3000]}
"""
    try:
        response = genai.Client(api_key=get_gemini_key()).models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        if not response.text:
            return json_error("Gemini returned no text.", 502)
        return jsonify(output=response.text)
    except Exception as exc:
        app.logger.exception("Production generation failed")
        return json_error(str(exc), 502)


@app.errorhandler(413)
def request_too_large(_error):
    return json_error("Request is too large.", 413)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8080")),
        debug=False,
    )
