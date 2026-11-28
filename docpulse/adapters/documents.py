"""Document upload adapter for supported file formats."""

from io import BytesIO


def read_document(upload) -> str:
    name = upload.name.lower()
    data = upload.getvalue()
    if name.endswith((".txt", ".md", ".rst", ".csv", ".log")):
        return data.decode("utf-8", errors="replace")
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("PDF support requires pypdf. Install requirements.txt and try again.") from exc
        return "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(data)).pages)
    if name.endswith(".docx"):
        try:
            from docx import Document
        except ImportError as exc:
            raise ValueError("Word support requires python-docx. Install requirements.txt and try again.") from exc
        return "\n".join(paragraph.text for paragraph in Document(BytesIO(data)).paragraphs)
    raise ValueError("Choose a .txt, .md, .rst, .csv, .log, .pdf, or .docx file.")
