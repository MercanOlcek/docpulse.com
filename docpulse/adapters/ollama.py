"""Local Ollama API adapter."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaGenerator:
    def __init__(self, url: str, model: str, timeout: int = 300) -> None:
        self.url = url
        self.model = model
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        payload = json.dumps({
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "10m",
            "options": {"temperature": 0.2, "num_ctx": 32768, "num_predict": 600},
        }).encode("utf-8")
        request = Request(
            f"{self.url}/api/generate", data=payload,
            headers={"Content-Type": "application/json"}, method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code == 404:
                raise RuntimeError(f"Ollama model '{self.model}' is not installed. Run: ollama pull {self.model}") from exc
            raise RuntimeError(f"Ollama returned HTTP {exc.code}.") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError(f"Can't reach Ollama at {self.url}. Start Ollama and check its address.") from exc
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise RuntimeError("Ollama returned an invalid response.") from exc

        summary = result.get("response", "").strip()
        if not summary:
            raise RuntimeError("Ollama returned an empty summary.")
        return summary
