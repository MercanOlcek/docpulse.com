# DocPulse

A lightweight document summarizer. The browser UI is static HTML, and a FastAPI endpoint sends extracted text to Gemini Flash-Lite. The API key stays on the server.

## Deploy on Vercel

Import this repository into Vercel with the project root set to the repository root. Vercel detects the FastAPI `app` exported from `app.py`; no custom build command is needed. Add `gemini_api_key` under Project Settings → Environment Variables, then redeploy. `.env` is only for local use and is ignored by Git.

The default model is `gemini-3.5-flash-lite`. You can set `GEMINI_MODEL` or `AI_PROVIDER` as Vercel environment variables. The free tier has quotas and Google's free-tier data terms apply to submitted documents. Check [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing).

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Add your API key to `.env` in the project root:

```dotenv
gemini_api_key=your-key
```

Then open http://127.0.0.1:8000. Ollama can be selected with `AI_PROVIDER=ollama`; set `OLLAMA_URL` and `OLLAMA_MODEL` for its endpoint and model.

## Project structure

This uses a small Ports & Adapters (hexagonal) layout. `docpulse/summarizer.py` is the application core and depends on `TextGenerator` in `docpulse/ports.py`. `docpulse/adapters/` contains Gemini, Ollama, and file-extraction adapters. `app.py` is the FastAPI web adapter; `index.html`, `styles.css`, and `app.js` are the browser interface.
