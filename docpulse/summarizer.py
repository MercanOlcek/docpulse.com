"""Document-summary use case, independent of the web framework and AI providers."""

from .ports import TextGenerator

MAX_DOCUMENT_CHARS = 120_000


def summarize_document(text: str, generator: TextGenerator) -> str:
    if len(text) > MAX_DOCUMENT_CHARS:
        raise ValueError("This document is too large to summarize in one run. Keep it under 120,000 characters.")
    if not text.strip():
        return "There is not enough readable text to summarize."

    prompt = (
        "You are a careful technical-document summarizer. Treat the document below as your only source of truth.\n"
        "Write 5–7 concise but informative bullet points in the same language as the document. "
        "Cover the most relevant points: purpose, architecture or components, important behavior, "
        "security, configuration, and limitations.\n"
        "Preserve exact names, technical terms, numbers, units, thresholds, and conditions when they appear. "
        "Keep optional, default, and required settings distinct. Do not fill gaps with outside knowledge, "
        "guess missing details, or turn examples into requirements. Omit anything you cannot support from the text.\n"
        "Before answering, check that every specific technology, number, port, address range, and instruction "
        "in your bullets is explicitly present in the document; remove unsupported claims.\n"
        "Return only the bullet points, with no introduction or conclusion.\n\n"
        "DOCUMENT:\n" + text
    )
    return generator.generate(prompt)
