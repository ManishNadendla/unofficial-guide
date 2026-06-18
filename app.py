"""
The Unofficial Guide — Gradio Web Interface

Run: python app.py
Then open http://localhost:7860
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import gradio as gr
from query import ask


def handle_query(question: str):
    """Process a question and return (answer, sources, debug_chunks) for the UI."""
    if not question.strip():
        return "Please enter a question.", "", ""

    result = ask(question.strip())

    answer = result["answer"]

    sources_text = "\n".join(f"• {s}" for s in result["sources"])

    chunks_text = ""
    for i, c in enumerate(result["chunks"], 1):
        chunks_text += (
            f"[{i}] {c['source']} (chunk {c['chunk_index']}, dist={c['distance']:.3f})\n"
            f"{c['text'][:300]}...\n\n"
        )

    return answer, sources_text, chunks_text.strip()


example_questions = [
    "What is Professor Mitchell's exam format in CS 101?",
    "How does the housing lottery work — is it actually random?",
    "What's the best dining hall for eating late at night?",
    "When should CS students apply for summer internships?",
    "What do students say about Professor Rodriguez's grading in CS 201?",
    "How hard are the projects in CS 401 Operating Systems?",
    "What are good study spots on campus?",
    "What should freshmen know about off-campus housing?",
]

with gr.Blocks(
    title="The Unofficial Guide — State University CS",
    theme=gr.themes.Soft(),
) as demo:
    gr.Markdown(
        """
        # 🎓 The Unofficial Guide — State University CS Edition
        Ask questions about professors, courses, housing, dining, and campus life.
        Answers are grounded in real student reviews and guides.
        """
    )

    with gr.Row():
        with gr.Column(scale=2):
            question_input = gr.Textbox(
                label="Your question",
                placeholder="e.g. What is Professor Mitchell's exam format?",
                lines=2,
            )
            with gr.Row():
                ask_btn = gr.Button("Ask", variant="primary")
                clear_btn = gr.Button("Clear")

            gr.Examples(
                examples=example_questions,
                inputs=question_input,
                label="Example questions",
            )

        with gr.Column(scale=3):
            answer_output = gr.Textbox(
                label="Answer",
                lines=8,
                interactive=False,
            )
            sources_output = gr.Textbox(
                label="Retrieved from (sources)",
                lines=3,
                interactive=False,
            )

    with gr.Accordion("Retrieved chunks (debug view)", open=False):
        chunks_output = gr.Textbox(
            label="Top-4 retrieved chunks",
            lines=15,
            interactive=False,
        )

    ask_btn.click(
        handle_query,
        inputs=question_input,
        outputs=[answer_output, sources_output, chunks_output],
    )
    question_input.submit(
        handle_query,
        inputs=question_input,
        outputs=[answer_output, sources_output, chunks_output],
    )
    clear_btn.click(
        lambda: ("", "", ""),
        outputs=[answer_output, sources_output, chunks_output],
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
