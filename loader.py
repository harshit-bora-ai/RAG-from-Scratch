"""loader.py: read every handbook file in a folder.

load_documents("docs") returns:
    [{"source": "leave_policy.md", "text": "..."}, ...]

Supported: .md, .txt, .pdf (PDF needs `pip install pypdf`).
"""

from pathlib import Path

SUPPORTED = {".md", ".txt", ".pdf"}


def read_text_file(path: Path) -> str:
        # utf-8-sig also strips the hidden BOM that some Windows editors add
    return path.read_text(encoding="utf-8-sig")


def read_pdf_file(path: Path) -> str:
    from pypdf import PdfReader  # imported here so .md/.txt work without pypdf

    reader = PdfReader(path)
    pages = [page.extract_text() or "" for page in reader.pages]
    # A blank line between pages, so the chunker sees a paragraph break there
    return "\n\n".join(p.strip() for p in pages if p.strip())


def load_documents(folder: str = "docs") -> list[dict]:
    folder_path = Path(folder)
    if not folder_path.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder_path.resolve()}")

    documents = []
    # sorted() so the order is the same on every machine and every run
    for path in sorted(folder_path.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED:
            continue

        if path.suffix.lower() == ".pdf":
            text = read_pdf_file(path)
        else:
            text = read_text_file(path)

        text = text.strip()
        if not text:
            print(f"Skipping empty file: {path.name}")
            continue

        documents.append({
            # path relative to the folder, e.g. "leave_policy.md"
            "source": path.relative_to(folder_path).as_posix(),
            "text": text,
        })

    return documents


if __name__ == "__main__":
    docs = load_documents("docs")
    print(f"Loaded {len(docs)} documents:")
    for d in docs:
        print(f"  {d['source']:<25} {len(d['text']):>6} characters")
