# DocPulse.com

A Streamlit document summarizer. By default it sends extracted document text to Google's hosted Gemini API, so the model runs on Google's servers rather than on this PC. It uses Gemini Flash-Lite and makes one request per summary.

## Set up the hosted model

1. Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Open `.env` in the project folder and paste the key after `GEMINI_API_KEY=`. The app loads this file on startup. Alternatively, set the environment variable directly:

   ```bash
   export GEMINI_API_KEY="your-key"
   streamlit run app.py
   ```

   Or create `.streamlit/secrets.toml` with:

   ```toml
   GEMINI_API_KEY = "your-key"
   ```

   Keep that secrets file private. The app reads the key on the server and does not send it to the browser.

The default model is `gemini-3.5-flash-lite`, chosen for fast, cost-efficient text tasks. Override it with `GEMINI_MODEL` if needed. Google lists free input and output for this model within its quotas; limits can change. Google's free-tier terms say submitted content may be used to improve its products, so avoid sending sensitive documents unless you're comfortable with those terms. See [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing).

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

To use local Ollama instead, set `AI_PROVIDER=ollama`, install and start Ollama, and set `OLLAMA_MODEL` if you want a different model. For remote Gemini, use `AI_PROVIDER=gemini` (the default).

Documents are sent only to the configured AI provider. When the app is hosted, configure its environment variable or Streamlit secret on that host.

## Project structure

This is a small Ports & Adapters (hexagonal) layout. `docpulse/summarizer.py` is the application core and depends on the `TextGenerator` port in `docpulse/ports.py`. The Gemini and Ollama implementations live in `docpulse/adapters/`; document extraction is another adapter. `app.py` is the Streamlit driving adapter. The core does not import Streamlit or a provider SDK, so providers can be swapped without changing summary rules.
