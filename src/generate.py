"""
Grounded response generation using Groq.

Design principle: the LLM is explicitly instructed to answer ONLY from the
retrieved context. If the context doesn't contain the answer, it must say so
rather than draw on its training knowledge.

Source attribution is enforced both in the system prompt and programmatically
— the calling code appends retrieved source filenames regardless of whether
the model cites them in its answer.
"""

import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are a helpful assistant for State University students.
You answer questions using ONLY the information provided in the context passages below.

Rules you must follow:
1. Base your answer entirely on the provided context. Do not use outside knowledge.
2. If the context does not contain enough information to answer the question, say exactly:
   "I don't have enough information on that in the available documents."
3. Be specific and cite details from the context (names, numbers, dates) rather than giving vague answers.
4. Keep your answer concise — 2–5 sentences unless more detail is clearly needed.
5. Do not speculate or extrapolate beyond what the context states.
"""

CONTEXT_TEMPLATE = """Context passages:
{context}

Question: {question}

Answer (based only on the context above):"""


def format_context(chunks: list[dict]) -> str:
    """Format retrieved chunks into a numbered context block for the prompt."""
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(f"[{i}] (Source: {chunk['source']})\n{chunk['text']}")
    return "\n\n".join(parts)


def generate(question: str, chunks: list[dict]) -> dict:
    """
    Generate a grounded answer from retrieved chunks.

    Returns:
        {
            "answer":  str,        # LLM response grounded in chunks
            "sources": list[str],  # unique source filenames from retrieved chunks
        }
    """
    client = Groq(api_key=os.environ["GROQ_API_KEY"])

    context = format_context(chunks)
    user_message = CONTEXT_TEMPLATE.format(context=context, question=question)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.1,  # Low temperature for factual, grounded responses
        max_tokens=512,
    )

    answer = response.choices[0].message.content.strip()

    # Programmatically guarantee source attribution regardless of LLM output
    sources = list(dict.fromkeys(c["source"] for c in chunks))

    return {"answer": answer, "sources": sources}
