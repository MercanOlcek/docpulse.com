"""Vercel-compatible HTTP adapter for DocPulse."""

from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response

from docpulse.adapters.documents import read_document
from docpulse.adapters.gemini import GeminiGenerator
from docpulse.adapters.ollama import OllamaGenerator
from docpulse.settings import (
    AI_PROVIDER,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OLLAMA_MODEL,
    OLLAMA_URL,
)
from docpulse.summarizer import summarize_document

APP_DIR = Path(__file__).resolve().parent
app = FastAPI(title="DocPulse", docs_url=None, redoc_url=None)


def make_generator():
    if AI_PROVIDER == "gemini":
        if not GEMINI_API_KEY:
            raise HTTPException(
                status_code=503,
                detail="Add gemini_api_key in Vercel Project Settings → Environment Variables, then redeploy.",
            )
        return GeminiGenerator(GEMINI_API_KEY, GEMINI_MODEL)
    if AI_PROVIDER == "ollama":
        return OllamaGenerator(OLLAMA_URL, OLLAMA_MODEL)
    raise HTTPException(status_code=500, detail="AI_PROVIDER must be 'gemini' or 'ollama'.")


@app.get("/", response_class=HTMLResponse)
async def home():
    return HTMLResponse((APP_DIR / "index.html").read_text(encoding="utf-8"))


@app.get("/styles.css")
async def stylesheet():
    return Response((APP_DIR / "styles.css").read_text(encoding="utf-8"), media_type="text/css")


@app.get("/app.js")
async def javascript():
    return Response((APP_DIR / "app.js").read_text(encoding="utf-8"), media_type="text/javascript")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/summarize")
async def summarize(text: str = Form(default=""), file: UploadFile | None = File(default=None)):
    try:
        source = text
        if file is not None and file.filename:
            data = await file.read()
            source = read_document(file.filename, data)
        if not source.strip():
            raise HTTPException(status_code=400, detail="Upload a document or paste text first.")

        summary = summarize_document(source, make_generator())
        return {
            "summary": summary,
            "words": len(source.split()),
            "model": GEMINI_MODEL if AI_PROVIDER == "gemini" else OLLAMA_MODEL,
        }
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=413 if "too large" in str(exc) else 400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
