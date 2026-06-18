"""
Evaluation script — runs the 5 test questions from planning.md
and records results for the README evaluation report.

Run AFTER building the index:
    python src/embed.py
    python evaluate.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from query import ask

EVAL_QUESTIONS = [
    {
        "id": 1,
        "question": "What is Professor Mitchell's exam format in CS 101?",
        "expected": (
            "Closed-book with a one-page reference sheet published in advance. "
            "Midterm covers loops, conditionals, and functions. Final is cumulative "
            "with emphasis on recursion and basic data structures. Practice exams from "
            "past semesters are nearly identical in format to the real thing."
        ),
    },
    {
        "id": 2,
        "question": "How does the housing lottery work — is it actually random?",
        "expected": (
            "The lottery is tiered by class year: seniors get the earliest windows, "
            "then juniors, sophomores, then freshmen get what's left. Within each tier, "
            "the appointment window IS randomized. Freshmen are assigned housing directly "
            "and do not participate in the lottery."
        ),
    },
    {
        "id": 3,
        "question": "What should I know about Professor Rodriguez's grading in CS 201?",
        "expected": (
            "Grade scale: 90-100=A, 80-89=B, 70-79=C. Class exam average is usually "
            "mid-60s. Curve applies to the final grade, not individual exams. Weekly "
            "reading quizzes are 15% of the grade. Live demo grading for labs requires "
            "explaining your code."
        ),
    },
    {
        "id": 4,
        "question": "What is the best dining option for eating late at night on campus?",
        "expected": (
            "Northside Commons is open the latest (until 11pm) and runs a Late Night "
            "menu from 10-11pm featuring grilled cheese, quesadillas, soups, and soft-serve "
            "ice cream. There is also a food truck near the library on Thursday-Saturday "
            "nights from 11pm-2am that accepts meal swipes until midnight."
        ),
    },
    {
        "id": 5,
        "question": "When should CS students apply for summer internships at large tech companies?",
        "expected": (
            "Apply in September-October of the fall semester, not spring. FAANG-adjacent "
            "companies close applications in October or November. The CS career coordinator "
            "Maria Gomez runs a session on internship timing in late September."
        ),
    },
]


def run_evaluation():
    print("=" * 70)
    print("EVALUATION REPORT — The Unofficial Guide RAG System")
    print("=" * 70)

    results = []

    for item in EVAL_QUESTIONS:
        print(f"\n{'─' * 70}")
        print(f"Question {item['id']}: {item['question']}")
        print(f"\nExpected answer:\n  {item['expected']}")

        result = ask(item["question"])

        print(f"\nSystem response:\n  {result['answer']}")
        print(f"\nSources cited: {', '.join(result['sources'])}")

        print("\nRetrieved chunks:")
        for i, c in enumerate(result["chunks"], 1):
            print(f"  [{i}] dist={c['distance']:.3f} | {c['source']} (chunk {c['chunk_index']})")
            print(f"       {c['text'][:200]}...")

        accuracy = input("\nAccuracy judgment [accurate / partially / inaccurate]: ").strip().lower()
        if accuracy not in ("accurate", "partially", "inaccurate"):
            accuracy = "partially"

        notes = input("Notes on retrieval/generation (press Enter to skip): ").strip()

        results.append({
            **item,
            "system_response": result["answer"],
            "sources": result["sources"],
            "chunks": result["chunks"],
            "accuracy": accuracy,
            "notes": notes,
        })

    print("\n\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    for r in results:
        print(f"  Q{r['id']}: {r['accuracy'].upper()} — {r['question'][:60]}")

    return results


if __name__ == "__main__":
    run_evaluation()
