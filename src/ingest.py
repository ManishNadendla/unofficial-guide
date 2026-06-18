"""
Document ingestion pipeline.
Loads .txt files from data/raw/, cleans them, and returns structured document dicts.
"""
import re
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data" / "raw"


def load_documents() -> list[dict]:
    """Load and clean all .txt documents from data/raw/."""
    docs = []
    for path in sorted(DATA_DIR.glob("*.txt")):
        raw = path.read_text(encoding="utf-8")
        cleaned = clean_text(raw)
        if cleaned:
            docs.append({"source": path.name, "text": cleaned})
    return docs


def clean_text(text: str) -> str:
    """Remove HTML artifacts and normalize whitespace."""
    # Strip HTML tags
    text = re.sub(r"<[^>]+>", "", text)
    # Decode common HTML entities
    replacements = {
        "&amp;": "&", "&nbsp;": " ", "&#39;": "'",
        "&quot;": '"', "&lt;": "<", "&gt;": ">", "&mdash;": "—",
    }
    for entity, char in replacements.items():
        text = text.replace(entity, char)
    # Collapse runs of 3+ blank lines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Collapse multiple spaces (but not newlines)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


if __name__ == "__main__":
    docs = load_documents()
    print(f"Loaded {len(docs)} documents:")
    for d in docs:
        print(f"  {d['source']}: {len(d['text'])} chars")
