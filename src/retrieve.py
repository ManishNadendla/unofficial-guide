"""
Retrieval module.

Given a user query string, returns the top-k most semantically similar
chunks along with their source document and distance score.

Distance is cosine distance (0 = identical, 1 = orthogonal, 2 = opposite).
Scores below ~0.5 indicate strong relevance.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import chromadb
from sentence_transformers import SentenceTransformer

from embed import CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL

from typing import Optional

_model: Optional[SentenceTransformer] = None
_collection: Optional[chromadb.Collection] = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def _get_collection() -> chromadb.Collection:
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = client.get_collection(COLLECTION_NAME)
    return _collection


def retrieve(query: str, k: int = 4) -> list[dict]:
    """
    Retrieve the top-k chunks most relevant to `query`.

    Returns a list of dicts:
        {
            "text":        str,   # chunk text
            "source":      str,   # source filename
            "chunk_index": int,   # position in source document
            "distance":    float, # cosine distance (lower = more relevant)
        }
    """
    model = _get_model()
    collection = _get_collection()

    query_embedding = model.encode([query]).tolist()[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append({
            "text": doc,
            "source": meta["source"],
            "chunk_index": meta["chunk_index"],
            "distance": round(dist, 4),
        })

    return chunks


if __name__ == "__main__":
    test_queries = [
        "What is Professor Mitchell's exam format?",
        "How does the housing lottery work?",
        "What are the best dining halls for late night food?",
    ]
    for q in test_queries:
        print(f"\nQuery: {q}")
        results = retrieve(q, k=4)
        for i, r in enumerate(results, 1):
            print(f"  [{i}] dist={r['distance']:.3f} | {r['source']} (chunk {r['chunk_index']})")
            print(f"       {r['text'][:150]}...")
