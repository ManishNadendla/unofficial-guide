"""
Chunking pipeline.

Strategy: paragraph-aware splitting with character-count fallback.
- Split on double newlines (paragraph boundaries) first to respect natural content units.
- If a paragraph is larger than chunk_size, split mechanically with overlap.
- Overlap ensures key facts that span a paragraph boundary appear in at least one chunk.

Chunk size: 400 characters
Overlap:    80 characters

See planning.md §Chunking Strategy for the reasoning behind these numbers.
"""

CHUNK_SIZE = 400
OVERLAP = 80


def _word_boundary(text: str, pos: int) -> int:
    """Snap `pos` forward to the next space (or end-of-string) to avoid mid-word cuts."""
    if pos >= len(text):
        return len(text)
    while pos < len(text) and text[pos] not in (" ", "\n"):
        pos += 1
    return pos


def split_large_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Mechanically split a long string into overlapping windows at word boundaries."""
    chunks = []
    start = 0
    while start < len(text):
        end = _word_boundary(text, start + chunk_size)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        # Move start back by overlap, snapping to a word boundary
        raw_start = end - overlap
        # Snap to next space so we don't begin mid-word
        start = _word_boundary(text, raw_start)
        if start >= end:
            start = end  # safety: don't get stuck
    return chunks


def chunk_document(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = OVERLAP,
) -> "list[str]":
    """
    Split a document into chunks using paragraph-first strategy.

    1. Split on double-newline paragraph boundaries.
    2. Accumulate paragraphs until the running buffer would exceed chunk_size.
    3. When the buffer is flushed, carry the last `overlap` characters into the
       next chunk to preserve cross-boundary context.
    4. Paragraphs that individually exceed chunk_size are split mechanically.
    """
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buffer = ""

    for para in paragraphs:
        if len(para) > chunk_size:
            # Flush current buffer first
            if buffer:
                chunks.append(buffer)
                buffer = buffer[-overlap:] if len(buffer) > overlap else buffer

            # Split the oversized paragraph itself
            sub_chunks = split_large_text(para, chunk_size, overlap)
            if buffer and sub_chunks:
                # Prepend overlap from buffer into the first sub-chunk
                sub_chunks[0] = (buffer + " " + sub_chunks[0]).strip()
            chunks.extend(sub_chunks[:-1])
            buffer = sub_chunks[-1] if sub_chunks else buffer
            continue

        candidate = (buffer + "\n\n" + para).strip() if buffer else para

        if len(candidate) <= chunk_size:
            buffer = candidate
        else:
            # Buffer is full — flush it, then start a new buffer with overlap
            if buffer:
                chunks.append(buffer)
                # Take last `overlap` chars but snap to a word boundary so we
                # don't carry a mid-word fragment into the next chunk
                raw = buffer[-overlap:] if len(buffer) > overlap else buffer
                space_pos = raw.find(" ")
                overlap_text = raw[space_pos + 1:].strip() if space_pos != -1 else raw
                buffer = (overlap_text + "\n\n" + para).strip() if overlap_text else para
            else:
                buffer = para

    if buffer:
        chunks.append(buffer)

    return [c for c in chunks if len(c) > 20]


def chunk_documents(docs: list[dict], chunk_size: int = CHUNK_SIZE, overlap: int = OVERLAP) -> list[dict]:
    """
    Chunk a list of document dicts into a flat list of chunk dicts.
    Each chunk dict carries: text, source, chunk_index.
    """
    all_chunks = []
    for doc in docs:
        pieces = chunk_document(doc["text"], chunk_size, overlap)
        for i, piece in enumerate(pieces):
            all_chunks.append({
                "text": piece,
                "source": doc["source"],
                "chunk_index": i,
            })
    return all_chunks


if __name__ == "__main__":
    from ingest import load_documents
    docs = load_documents()
    chunks = chunk_documents(docs)
    print(f"Total chunks: {len(chunks)}")
    print("\n--- 5 Sample Chunks ---")
    import random
    samples = random.sample(chunks, min(5, len(chunks)))
    for i, c in enumerate(samples, 1):
        print(f"\nChunk {i} (source: {c['source']}, index: {c['chunk_index']}):")
        print(f"  Length: {len(c['text'])} chars")
        print(f"  Text: {c['text'][:200]}...")
