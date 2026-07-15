from __future__ import annotations

from pathlib import Path


def extract_text_from_path(path: str | Path) -> str:
    source = Path(path)
    if source.suffix.lower() in {".txt", ".md"}:
        return source.read_text(encoding="utf-8")
    if source.suffix.lower() != ".pdf":
        raise ValueError(f"Unsupported report file type: {source.suffix}")

    try:
        import pdfplumber  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "PDF parsing requires pdfplumber. Install backend requirements or pass .txt during local tests."
        ) from exc

    pages: list[str] = []
    with pdfplumber.open(str(source)) as pdf:
        for page in pdf.pages:
            text = page.extract_text(x_tolerance=1, y_tolerance=3) or ""
            pages.append(text)
    return "\n\n".join(pages)

