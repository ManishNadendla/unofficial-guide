"""
Quick end-to-end smoke test. Run after setting GROQ_API_KEY in .env.
    python test_pipeline.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from query import ask

SMOKE_TESTS = [
    "What is Professor Mitchell's exam format in CS 101?",
    "How does the housing lottery work — is it actually random?",
    "What's the best dining hall for eating late at night?",
    "What is a sport that has never existed?",  # out-of-scope: should refuse
]

for q in SMOKE_TESTS:
    print(f"\n{'='*60}")
    print(f"Q: {q}")
    result = ask(q)
    print(f"A: {result['answer']}")
    print(f"Sources: {', '.join(result['sources'])}")
