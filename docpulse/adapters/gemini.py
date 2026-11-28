"""Google Gemini API adapter."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class GeminiGenerator:
    def __init__(self, api_key: str, model: str, timeout: int = 90) -> None:
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        payload = json.dumps({
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 1600,
                "thinkingConfig": {"thinkingLevel": "low"},
                "responseMimeType": "application/json",
                "responseJsonSchema": {
                    "type": "object",
                    "properties": {
                        "bullets": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "point": {"type": "string"},
                                    "evidence": {"type": "string"},
                                },
                                "required": ["point", "evidence"],
                            },
                        },
                    },
                    "required": ["bullets"],
                },
            },
        }).encode("utf-8")
        request = Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
            data=payload,
            headers={"Content-Type": "application/json", "x-goog-api-key": self.api_key},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            try:
                body = json.loads(exc.read().decode("utf-8", errors="replace"))
                detail = body.get("error", {}).get("message", "")
            except (json.JSONDecodeError, AttributeError):
                detail = ""
            if exc.code == 429:
                raise RuntimeError("Gemini's free request limit was reached. Wait a bit and try again.") from exc
            if exc.code in (401, 403):
                raise RuntimeError("Gemini rejected the API key. Check gemini_api_key in .env.") from exc
            if exc.code == 404:
                raise RuntimeError(f"Gemini model '{self.model}' was not found. Check GEMINI_MODEL.") from exc
            raise RuntimeError(f"Gemini returned HTTP {exc.code}: {detail[:240] or 'request failed'}") from exc
        except URLError as exc:
            reason = str(exc.reason)
            if "Name or service not known" in reason or "Temporary failure in name resolution" in reason:
                raise RuntimeError(
                    "This computer could not resolve Google's API address. Check DNS or proxy settings "
                    "on the server running DocPulse; the document and prompt were not sent."
                ) from exc
            raise RuntimeError(f"Could not connect to Google's API: {reason}") from exc
        except TimeoutError as exc:
            raise RuntimeError("Google's API connection timed out. Check the server's network or proxy settings.") from exc
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise RuntimeError("Gemini returned an invalid response.") from exc

        try:
            summary = "".join(
                part.get("text", "")
                for candidate in result.get("candidates", [])[:1]
                for part in candidate.get("content", {}).get("parts", [])
            ).strip()
        except (AttributeError, TypeError):
            summary = ""
        if not summary:
            raise RuntimeError("Gemini returned no summary. Try a shorter document.")
        return summary
