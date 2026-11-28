"""Document-summary use case, independent of the web framework and AI providers."""

from .ports import TextGenerator

MAX_DOCUMENT_CHARS = 120_000


def summarize_document(text: str, generator: TextGenerator) -> str:
    if len(text) > MAX_DOCUMENT_CHARS:
        raise ValueError("This document is too large to summarize in one run. Keep it under 120,000 characters.")
    if not text.strip():
        return "There is not enough readable text to summarize."

    prompt = (
        "Summarize the document in 5 short bullet points. Use its language. "
        "Keep the main ideas, conclusions, important names, numbers, and caveats. "
        "Do not add facts. Return only the summary.\n\nDOCUMENT:\n" + text
    )
    return generator.generate(prompt)
