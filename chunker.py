"""chunker.py: split documents into overlapping chunks.

Rules:
  1. Every chunk is at most CHUNK_SIZE characters (500).
  2. Paragraphs are never cut in half. Whole paragraphs are packed into a
     chunk until the next one would not fit.
  3. Only a paragraph that is longer than CHUNK_SIZE on its own gets split,
     first at sentence ends, and as a last resort at word boundaries.
  4. Each chunk starts with the last ~OVERLAP characters (100) of the chunk
     before it, so a fact near a boundary appears in both chunks.

chunk_documents(load_documents("docs")) returns:
    [{"source": "leave_policy.md", "chunk_id": 0, "text": "..."}, ...]
"""

import re

CHUNK_SIZE = 500
OVERLAP = 100
SEPARATOR = "\n\n"  # paragraphs are joined back with a blank line


def split_paragraphs(text: str) -> list[str]:
    """Split on blank lines and drop empty pieces."""
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def split_long_paragraph(paragraph: str, size: int) -> list[str]:
    """Split one paragraph that is longer than `size` into pieces <= size."""
    sentences = re.split(r"(?<=[.!?])\s+", paragraph)

    # A single sentence that is still too long gets split at spaces
    units = []
    for sentence in sentences:
        if len(sentence) <= size:
            units.append(sentence)
        else:
            units.extend(split_on_words(sentence, size))

    # Pack sentences back together, up to `size`
    pieces, current = [], ""
    for unit in units:
        candidate = f"{current} {unit}" if current else unit
        if len(candidate) <= size:
            current = candidate
        else:
            pieces.append(current)
            current = unit
    if current:
        pieces.append(current)
    return pieces


def split_on_words(text: str, size: int) -> list[str]:
    pieces, current = [], ""
    for word in text.split():
        while len(word) > size:  # a "word" longer than size, e.g. a long URL
            if current:
                pieces.append(current)
                current = ""
            pieces.append(word[:size])
            word = word[size:]
        candidate = f"{current} {word}" if current else word
        if len(candidate) <= size:
            current = candidate
        else:
            pieces.append(current)
            current = word
    if current:
        pieces.append(current)
    return pieces


def overlap_tail(text: str, max_chars: int) -> str:
    """The last ~max_chars of text, starting at a word boundary."""
    if max_chars <= 0:
        return ""
    tail = text[-max_chars:]
    if len(tail) < len(text):
        # we probably landed mid-word: skip forward to the next space
        space = tail.find(" ")
        if space != -1:
            tail = tail[space + 1:]
    return tail.strip()


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = OVERLAP) -> list[str]:
      if size <= 0 or not 0 <= overlap < size:
        raise ValueError("size must be positive and overlap between 0 and size - 1")
    # Step 1: paragraphs, with any oversized paragraph split into pieces
    pieces = []
    for paragraph in split_paragraphs(text):
        if len(paragraph) <= size:
            pieces.append(paragraph)
        else:
            pieces.extend(split_long_paragraph(paragraph, size))

    # Step 2: pack pieces into chunks, starting each new chunk with an overlap
    chunks = []
    current = ""
    for piece in pieces:
        candidate = f"{current}{SEPARATOR}{piece}" if current else piece
        if len(candidate) <= size:
            current = candidate
            continue

        # The piece doesn't fit: close this chunk and start the next one
        chunks.append(current)
        # Shrink the overlap if needed so overlap + piece still fits in size
        room = size - len(piece) - len(SEPARATOR)
        tail = overlap_tail(current, min(overlap, room))
        current = f"{tail}{SEPARATOR}{piece}" if tail else piece

    if current:
        chunks.append(current)
    return chunks


def chunk_documents(documents: list[dict], size: int = CHUNK_SIZE,
                    overlap: int = OVERLAP) -> list[dict]:
    chunks = []
    for doc in documents:
        for i, text in enumerate(chunk_text(doc["text"], size, overlap)):
            chunks.append({"source": doc["source"], "chunk_id": i, "text": text})
    return chunks


if __name__ == "__main__":
    from loader import load_documents

    chunks = chunk_documents(load_documents("docs"))
      if not chunks:
        raise SystemExit("No documents found in docs/")
    print(f"{len(chunks)} chunks, longest is {max(len(c['text']) for c in chunks)} characters\n")

    # Show the first two chunks of one file, to see the overlap
    first = [c for c in chunks if c["source"] == "leave_policy.md"][:2]
    for c in first:
        print(f"--- [{c['source']}] chunk {c['chunk_id']} ({len(c['text'])} chars) ---")
        print(c["text"])
        print()
