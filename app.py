"""Streamlit user-interface adapter for DocPulse."""

import re

import streamlit as st

from docpulse.adapters.documents import read_document
from docpulse.adapters.gemini import GeminiGenerator
from docpulse.adapters.ollama import OllamaGenerator
from docpulse.settings import (
    AI_PROVIDER,
    APP_DIR,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OLLAMA_MODEL,
    OLLAMA_URL,
)
from docpulse.summarizer import summarize_document

st.set_page_config(page_title="DocPulse.com", page_icon="▤", layout="wide", initial_sidebar_state="collapsed")

CSS = (APP_DIR / "styles.css").read_text(encoding="utf-8")
HTML_TEMPLATES = (APP_DIR / "templates.html").read_text(encoding="utf-8")
COLORS = (
    "--ink:#e5e9e6; --muted:#a3afaa; --paper:#202623; --card:#292f2b; "
    "--line:#414a44; --green:#91b49d; --button-hover:#73977f; "
    "--input:#252b27; --rule:#414a44;"
)
st.markdown(f"<style>{CSS}\n:root {{{COLORS}}}</style>", unsafe_allow_html=True)


def html_template(name: str) -> str:
    match = re.search(rf'<template id="{re.escape(name)}">(.*?)</template>', HTML_TEMPLATES, re.S)
    if not match:
        raise ValueError(f"Missing HTML template: {name}")
    return match.group(1).strip()


def make_generator():
    if AI_PROVIDER == "gemini":
        api_key = GEMINI_API_KEY
        if not api_key:
            try:
                api_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
            except (FileNotFoundError, RuntimeError):
                pass
        if not api_key:
            raise RuntimeError("Add your Gemini key to GEMINI_API_KEY= in the project .env file, then restart Streamlit.")
        return GeminiGenerator(api_key, GEMINI_MODEL)
    if AI_PROVIDER == "ollama":
        return OllamaGenerator(OLLAMA_URL, OLLAMA_MODEL)
    raise RuntimeError("AI_PROVIDER must be 'gemini' or 'ollama'.")


st.markdown(html_template("brand"), unsafe_allow_html=True)
left, right = st.columns([1, 1], gap="large")

with left:
    st.markdown('<div class="panel-title">01 — Your document</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload a file", type=["txt", "md", "rst", "csv", "log", "pdf", "docx"],
        label_visibility="collapsed",
    )
    st.caption("TXT, Markdown, PDF, Word, CSV or log file")
    pasted_text = st.text_area(
        "Or paste text", height=240,
        placeholder="Paste notes, a guide, or a few pages of documentation…",
    )
    st.caption(f"Balanced summary · {AI_PROVIDER.title()} AI")
    make_summary = st.button("Make summary", use_container_width=True, key="summary")

with right:
    st.markdown('<div class="panel-title">02 — The short version</div>', unsafe_allow_html=True)
    if make_summary:
        try:
            source = read_document(uploaded) if uploaded else pasted_text
            if not source.strip():
                st.info("Add a document or paste some text to get started.")
            else:
                generator = make_generator()
                model = GEMINI_MODEL if AI_PROVIDER == "gemini" else OLLAMA_MODEL
                with st.spinner(f"Summarizing with {model}…"):
                    summary = summarize_document(source, generator)
                st.markdown(summary)
                st.caption(f"{len(source.split()):,} words · {model}")
        except Exception as exc:
            st.error(str(exc))
    else:
        st.markdown(html_template("summary_hint"), unsafe_allow_html=True)

st.markdown(html_template("footer_rule"), unsafe_allow_html=True)
