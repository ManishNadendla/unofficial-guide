"""
Embedding and vector store pipeline.

Embeds all chunks with all-MiniLM-L6-v2 and stores them in ChromaDB
with source and chunk_index metadata for attribution during retrieval.

Run this script once (or after updating documents) to rebuild the index:
    python src/embed.py
"""

import sys
from pathlib import Path

# Allow running as a script from the project root
sys.path.insert(0, str(Path(__file__).parent))

import chromadb
from sentence_transformers import SentenceTransformer

from ingest import load_documents
from chunk import chunk_documents

CHROMA_DIR = str(Path(__file__).parent.parent / "chroma_db")
COLLECTION_NAME = "unofficial_guide"
EMBED_MODEL = "all-MiniLM-L6-v2"


def get_chroma_collection(reset: bool = False) -> chromadb.Collection:
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def build_index(reset: bool = True) -> None:
    print("Loading documents...")
    docs = load_documents()
    print(f"  {len(docs)} documents loaded")

    print("Chunking...")
    chunks = chunk_documents(docs)
    print(f"  {len(chunks)} chunks produced")

    print(f"Loading embedding model: {EMBED_MODEL}")
    model = SentenceTransformer(EMBED_MODEL)

    print("Embedding chunks...")
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, show_progress_bar=True)
    embeddings = embeddings.tolist()

    print("Storing in ChromaDB...")
    collection = get_chroma_collection(reset=reset)

    # ChromaDB requires unique string IDs
    ids = [f"{c['source']}__chunk{c['chunk_index']}" for c in chunks]
    metadatas = [{"source": c["source"], "chunk_index": c["chunk_index"]} for c in chunks]

    # Upsert in batches of 500 to avoid memory issues
    batch_size = 500
    for i in range(0, len(chunks), batch_size):
        collection.upsert(
            ids=ids[i : i + batch_size],
            embeddings=embeddings[i : i + batch_size],
            documents=texts[i : i + batch_size],
            metadatas=metadatas[i : i + batch_size],
        )

    print(f"\nIndex built: {collection.count()} chunks in ChromaDB at {CHROMA_DIR}")


if __name__ == "__main__":
    build_index(reset=True)
