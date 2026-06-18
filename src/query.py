"""
End-to-end query pipeline.

Combines retrieval and generation into a single `ask()` function
consumed by both app.py (Gradio UI) and evaluate.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from retrieve import retrieve
from generate import generate


def ask(question: str, k: int = 4) -> dict:
    """
    Full RAG pipeline: retrieve relevant chunks, then generate a grounded answer.

    Returns:
        {
            "answer":  str,         # grounded response
            "sources": list[str],   # source filenames cited
            "chunks":  list[dict],  # raw retrieved chunks (for evaluation/debugging)
        }
    """
    chunks = retrieve(question, k=k)
    result = generate(question, chunks)
    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "chunks": chunks,
    }


if __name__ == "__main__":
    import json

    question = input("Ask a question: ").strip()
    if not question:
        question = "What is Professor Mitchell's exam format in CS 101?"

    result = ask(question)

    print(f"\nAnswer:\n{result['answer']}")
    print(f"\nSources: {', '.join(result['sources'])}")
    print("\nRetrieved chunks:")
    for i, c in enumerate(result["chunks"], 1):
        print(f"  [{i}] dist={c['distance']:.3f} | {c['source']}")
        print(f"       {c['text'][:200]}...")
