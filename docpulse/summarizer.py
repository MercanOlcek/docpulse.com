"""Document-summary use case, independent of the web framework and AI providers."""

import json
import ipaddress
import re
import unicodedata

from .ports import TextGenerator

MAX_DOCUMENT_CHARS = 120_000
TECHNICAL_TOKEN = re.compile(
    r"`([^`]+)`|\b[\w.-]*\d[\w.:/%-]*\b|(?<!\w)\w+(?:_\w+)+(?!\w)",
    re.UNICODE,
)
NETWORK_TOKEN = re.compile(r"(?<!\w)([\w:.]+/\d{1,3})(?!\w)")


def normalize_source(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).split()).casefold()


def has_supported_technical_tokens(point: str, evidence: str) -> bool:
    normalized_evidence = normalize_source(evidence)
    for match in TECHNICAL_TOKEN.finditer(point):
        token = match.group(1) or match.group(0)
        if normalize_source(token.strip("`")) not in normalized_evidence:
            return False
    for match in NETWORK_TOKEN.finditer(point):
        network = match.group(1)
        if ":" not in network and "." not in network:
            continue
        try:
            ipaddress.ip_network(network, strict=False)
        except ValueError:
            return False
    return True


def summarize_document(text: str, generator: TextGenerator) -> str:
    if len(text) > MAX_DOCUMENT_CHARS:
        raise ValueError("This document is too large to summarize in one run. Keep it under 120,000 characters.")
    if not text.strip():
        return "There is not enough readable text to summarize."

    prompt = (
        "Summarize this document as 4 to 7 concise, informative bullet points in the same language as the document. "
        "Treat the document as your only source. Cover its purpose, components, behavior, security, setup, "
        "and limitations where relevant. Preserve exact technical names and clearly distinguish required, "
        "optional, and default settings. Do not add outside knowledge, infer missing values, or turn examples "
        "into requirements.\n\n"
        "For every bullet, provide an evidence field copied verbatim from the document. The point must be "
        "supported by that exact excerpt. Copy all numbers, addresses, ports, identifiers, and units exactly. "
        "If the document's technical notation looks malformed or uncertain, do not silently correct it; omit it "
        "unless it is essential, in which case describe it as written in the source.\n\n"
        "Return JSON only, with this shape: {\"bullets\":[{\"point\":\"...\",\"evidence\":\"exact excerpt\"}]}.\n\n"
        "DOCUMENT:\n" + text
    )
    try:
        result = json.loads(generator.generate(prompt))
    except (json.JSONDecodeError, TypeError) as exc:
        raise RuntimeError("The model did not return a valid evidence-backed summary. Try again.") from exc
    if not isinstance(result, dict) or not isinstance(result.get("bullets"), list):
        raise RuntimeError("The model did not return a valid evidence-backed summary. Try again.")

    source = normalize_source(text)
    accepted = []
    for item in result.get("bullets", []):
        if not isinstance(item, dict):
            continue
        point = unicodedata.normalize("NFKC", str(item.get("point", ""))).strip()
        evidence = str(item.get("evidence", "")).strip()
        if not point or not evidence:
            continue
        if normalize_source(evidence) not in source:
            continue
        if not has_supported_technical_tokens(point, evidence):
            continue
        accepted.append(point)

    if not accepted:
        raise RuntimeError(
            "The model could not support its summary with exact text from the document. "
            "Try a text-based PDF or paste the document text."
        )
    return "\n".join(f"- {point}" for point in accepted[:7])
