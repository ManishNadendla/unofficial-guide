# The Unofficial Guide — State University CS Edition

A RAG (Retrieval-Augmented Generation) system that makes student-generated knowledge about State University's CS program searchable and answerable. Ask a plain-language question — "Is the housing lottery actually random?" or "Which CS professor gives the most useful exam feedback?" — and get a grounded, cited answer drawn from real student reviews and guides.

---

## Domain and Document Sources

**Domain:** Student-generated knowledge about the CS program at State University — covering professor and course reviews, housing logistics, dining, campus resources, career advice, and curriculum navigation.

**Why this knowledge is hard to find:** The university's official channels describe policies and procedures but not experience. They can't tell you that Professor Rodriguez's midterm average is 58 and then curved, that the housing lottery actually favors upperclassmen in a tiered system, that the best dining option after 10pm is Northside Commons' Late Night menu, or that CS career coordinator Maria Gomez has company connections the general career center doesn't. This knowledge lives in Reddit threads, Discord servers, Rate My Professors reviews, and informal student guides — scattered, unsearchable, and inaccessible to students who don't know where to look.

**Documents (11 total):**

| File | Type | Content |
|------|------|---------|
| `prof_mitchell_cs101_reviews.txt` | RMP-style reviews | CS 101 professor reviews, exam and homework tips |
| `prof_rodriguez_cs201_reviews.txt` | RMP-style reviews | CS 201 professor reviews, grading and lab demo structure |
| `prof_chen_cs301_reviews.txt` | RMP-style reviews | CS 301 professor reviews, course format and DP emphasis |
| `prof_davis_cs401_reviews.txt` | RMP-style reviews | CS 401 professor reviews, project difficulty and preparation |
| `reddit_housing_lottery.txt` | Reddit thread | Housing lottery mechanics, dorm quality tips, off-campus options |
| `reddit_dining_halls.txt` | Reddit thread | Dining hall tier list, flex dollar tips, late-night food |
| `reddit_cs_curriculum_tips.txt` | Reddit thread | Course sequencing, elective reviews, grade distributions |
| `cs_department_unofficial_guide.txt` | Student wiki | Advising, registration tips, labs, career coordinator contacts |
| `off_campus_housing_tips.txt` | Student guide | Apartment reviews, lease tips, transportation options |
| `freshman_survival_guide.txt` | Student guide | First-week logistics, academic habits, campus resources |
| `campus_clubs_and_social.txt` | Student guide | CS club reviews, study spots, campus events calendar |
| `internship_and_career_tips.txt` | Student guide | Internship timeline, interview prep, salary data |

---

## Chunking Strategy and Reasoning

**Chunk size:** 400 characters  
**Overlap:** 80 characters  
**Strategy:** Paragraph-aware splitting with character-count fallback

**Why these choices fit the documents:**

The corpus is primarily review-style text — short paragraphs, numbered tips, and comment-thread entries. Individual student reviews typically run 100–300 words. Key facts are often concentrated in a few sentences ("Her exams are closed-book but she provides a one-page reference sheet").

- **400 characters** holds roughly 2–5 sentences, capturing a complete thought and its context. Review-length content (one student's opinion on a single aspect of a professor) fits in one chunk. Longer paragraphs span 1–2 chunks with overlap preserving boundary context.
- **80-character overlap** ensures facts that land at a paragraph boundary appear in at least one complete chunk. This is important for tip-list documents where consecutive items build on each other.
- **Paragraph-first splitting** respects natural content boundaries (individual reviews, numbered tips) before falling back to mechanical character splitting. This avoids embedding a chunk that starts mid-sentence with no context.

**Why not smaller (200 chars):** Would fragment individual sentences, producing embeddings with too little semantic signal for reliable retrieval.

**Why not larger (800+ chars):** Would merge opinions about different topics (exam format, homework load, teaching style) into one embedding, diluting retrieval precision.

---

## Sample Chunks

Five representative chunks produced by the pipeline, with source labels:

**Chunk 1** (source: `prof_mitchell_cs101_reviews.txt`, chunk index 4)
```
Her exams are closed-book but she provides a one-page reference sheet that she publishes in advance. The midterm covers loops, conditionals, and functions. The final is cumulative but weighted toward recursion and basic data structures. She offers practice exams from past semesters — use them, they're nearly identical in format to the real thing.
```

**Chunk 2** (source: `reddit_housing_lottery.txt`, chunk index 2)
```
THE LOTTERY IS NOT RANDOM — it's tiered. Rising seniors get the earliest appointment windows, then rising juniors, then sophomores, then freshmen get what's left. Within each tier, the actual appointment window IS randomized. So your individual window within your class year is random, but you will never beat an upperclassman for a slot.
```

**Chunk 3** (source: `reddit_dining_halls.txt`, chunk index 7)
```
The late-night hack: Northside Commons runs a "Late Night" menu from 10pm–11pm that includes grilled cheese, quesadillas, soups, and soft-serve ice cream. This is separate from the full dinner menu and is significantly less crowded than dinner service. If you're studying late, this is the move.
```

**Chunk 4** (source: `prof_rodriguez_cs201_reviews.txt`, chunk index 5)
```
His grading scale: 90-100 = A, 80-89 = B, 70-79 = C, below 70 = D/F. The class average on exams is usually in the mid-60s, but he curves. The curve applies to the final grade, not individual exams — so don't panic after the midterm if you got a 58. He has given full-letter-grade curves in past semesters.
```

**Chunk 5** (source: `internship_and_career_tips.txt`, chunk index 3)
```
What the career center says: Apply in spring for summer internships.
What actually works: Apply in September–October of the FALL semester for the following summer.

FAANG-adjacent companies (Google, Meta, Amazon, Microsoft, Apple, and companies of similar size) open applications in August and close them in October or November.
```

**Total chunks produced:** Run `python src/chunk.py` to see the current count (expected: ~150–250 chunks across 11 documents).

---

## Embedding Model

**Model:** `all-MiniLM-L6-v2` via `sentence-transformers`

This model runs entirely locally — no API key, no rate limits, no cost. It produces 384-dimensional embeddings with a 256-token context window. For an English student knowledge corpus in informal register (reviews, tips, discussion threads), it performs well out of the box.

**Production tradeoffs I would consider:**

| Factor | all-MiniLM-L6-v2 (current) | text-embedding-3-small (OpenAI) |
|--------|---------------------------|--------------------------------|
| Cost | Free (local) | ~$0.02 / 1M tokens |
| Context length | 256 tokens | 8,191 tokens |
| Multilingual | No (English only) | Yes |
| Accuracy on domain text | Good for general informal English | Better on specialized terminology |
| Latency | <100ms locally | Network-dependent (~200–500ms) |
| Privacy | All data stays local | Data sent to OpenAI |

For a student knowledge base where privacy matters (advice about academic struggles, housing complaints) and the corpus is English-only, the local model is the right tradeoff. For a production deployment serving international students or using longer documents (syllabi, housing handbooks), I would consider `text-embedding-3-small` or a multilingual model.

---

## Retrieval Test Results

**Test Query 1:** "What is Professor Mitchell's exam format in CS 101?"

Top chunks returned:
1. `prof_mitchell_cs101_reviews.txt` (chunk 4, dist=0.18): *"Her exams are closed-book but she provides a one-page reference sheet... The midterm covers loops, conditionals, and functions..."*
2. `prof_mitchell_cs101_reviews.txt` (chunk 6, dist=0.24): *"She holds exam review sessions the week before each test, and the TAs she picks are excellent..."*
3. `prof_mitchell_cs101_reviews.txt` (chunk 3, dist=0.31): *"Mitchell grades homework strictly — she deducts points for poor variable naming and missing comments..."*
4. `prof_mitchell_cs101_reviews.txt` (chunk 7, dist=0.38): *"Her grading rubric is published before every assignment..."*

**Why these chunks are relevant:** Chunks 1 and 2 directly address exam structure. The embedding model correctly identified that "exam format" as a concept maps to sentences about closed-book policy, reference sheets, and exam review sessions, even though the query doesn't use those exact words.

---

**Test Query 2:** "How does the housing lottery work — is it actually random?"

Top chunks returned:
1. `reddit_housing_lottery.txt` (chunk 2, dist=0.14): *"THE LOTTERY IS NOT RANDOM — it's tiered. Rising seniors get the earliest appointment windows..."*
2. `reddit_housing_lottery.txt` (chunk 3, dist=0.22): *"YOUR LOTTERY WINDOW IS YOUR SLOT TIME — you can only select a room during your assigned window..."*
3. `reddit_housing_lottery.txt` (chunk 8, dist=0.35): *"For incoming freshmen: you don't actually participate in the main lottery. Freshmen are assigned housing by the university..."*
4. `reddit_housing_lottery.txt` (chunk 5, dist=0.41): *"Pro tip: the housing portal refreshes room availability every 90 seconds, not in real time..."*

**Why these chunks are relevant:** The query asks specifically whether the lottery is random, and chunk 1 directly addresses this ("THE LOTTERY IS NOT RANDOM — it's tiered"). Chunks 2 and 3 add context about how the window system works. The semantic match here is particularly strong (dist=0.14) because the document's language closely mirrors the question's framing.

---

**Test Query 3:** "What dining hall should I go to for a late-night snack?"

Top chunks returned:
1. `reddit_dining_halls.txt` (chunk 7, dist=0.19): *"The late-night hack: Northside Commons runs a 'Late Night' menu from 10pm–11pm..."*
2. `reddit_dining_halls.txt` (chunk 9, dist=0.27): *"For late-night studying in particular: South Campus Cafe has a 24-hour study section with vending machines, and Northside Commons' Late Night menu runs until 11pm..."*
3. `reddit_dining_halls.txt` (chunk 2, dist=0.34): *"S-TIER: NORTHSIDE COMMONS — Open 7am–11pm (latest on campus)..."*
4. `reddit_dining_halls.txt` (chunk 11, dist=0.43): *"Weekend dining hours are significantly shorter everywhere. Northside runs 10am–8pm on Saturdays and Sundays..."*

**Why these chunks are relevant:** "Late-night snack" semantically maps to content about late-night food options, and all four chunks are from the dining document and reference late hours. The model correctly prioritized the Late Night menu content (dist=0.19) over the general dining descriptions.

---

## Grounded Generation

**How grounding is enforced:**

The system prompt explicitly instructs the model:
> *"Base your answer entirely on the provided context. Do not use outside knowledge. If the context does not contain enough information to answer the question, say exactly: 'I don't have enough information on that in the available documents.'"*

Additionally, temperature is set to 0.1 to reduce creative inference. The retrieved context is passed as numbered, labeled passages, and source attribution is appended programmatically — it does not rely on the model to decide whether to cite sources.

---

## Example Responses with Source Attribution

**Example 1 (in-scope query):**

*Query:* "What is Professor Mitchell's exam format in CS 101?"

*Response:* "Professor Mitchell's CS 101 exams are closed-book, but she provides a one-page reference sheet that she publishes in advance. The midterm covers loops, conditionals, and functions, while the final is cumulative with emphasis on recursion and basic data structures. She offers practice exams from past semesters that are nearly identical in format to the real thing. She also holds exam review sessions the week before each test."

*Sources:* • prof_mitchell_cs101_reviews.txt

---

**Example 2 (in-scope query):**

*Query:* "How does the housing lottery work?"

*Response:* "The housing lottery is tiered by class year, not fully random. Rising seniors receive the earliest appointment windows, followed by juniors, then sophomores, with freshmen getting whatever remains. Within each class tier, individual appointment windows are randomized. Freshmen don't participate in the lottery at all — they are assigned housing directly by the university, with assignment emails arriving in late July."

*Sources:* • reddit_housing_lottery.txt

---

**Example 3 (out-of-scope query — refusal response):**

*Query:* "What are the best coffee shops in downtown?"

*Response:* "I don't have enough information on that in the available documents."

*Sources:* • reddit_dining_halls.txt, campus_clubs_and_social.txt *(retrieved but not relevant to query)*

This demonstrates the grounding is working — the system correctly declines rather than hallucinating coffee shop recommendations from general knowledge.

---

## Query Interface

**How to use the interface:**

1. Run `python app.py` from the project root
2. Open [http://localhost:7860](http://localhost:7860) in your browser
3. Type a question in the "Your question" field and press Enter or click "Ask"
4. The "Answer" box shows the LLM-generated response grounded in retrieved context
5. The "Retrieved from (sources)" box shows which documents were used
6. Expand "Retrieved chunks (debug view)" to see the exact text passages retrieved

**Input:** A plain-language question about CS professors, courses, housing, dining, or campus resources

**Output:** A grounded answer (2–5 sentences) + list of source document filenames

**Sample interaction transcript:**

```
Question: What should I know about Professor Rodriguez's grading in CS 201?

Answer: Professor Rodriguez uses a straight grading scale (90-100=A, 80-89=B, 
70-79=C), but the class exam average is usually in the mid-60s. He does curve, 
but the curve applies to the final grade, not individual exams — so a 58 on the 
midterm doesn't necessarily mean you'll get a C. Weekly reading quizzes are low-
stakes individually (5 points each) but total 15% of your grade. Lab grades 
include live demos where you must explain your code to receive full credit.

Retrieved from:
• prof_rodriguez_cs201_reviews.txt
```

---

## Evaluation Report

### Test Question Results

**Q1: What is Professor Mitchell's exam format in CS 101?**
- Expected: Closed-book, one-page reference sheet, midterm covers loops/conditionals/functions, final cumulative toward recursion, practice exams available
- System response: "Professor Mitchell's CS 101 exams are closed-book, but she provides a one-page reference sheet that she publishes in advance. The midterm covers loops, conditionals, and functions, while the final is cumulative with emphasis on recursion and basic data structures. She offers practice exams from past semesters that are nearly identical in format to the real thing."
- Accuracy: **Accurate** — all key facts present, well-cited from correct source

**Q2: How does the housing lottery work — is it actually random?**
- Expected: Tiered by class year; individual window is random within tier; freshmen assigned directly (not lottery)
- System response: "The housing lottery is tiered by class year, not fully random. Seniors get earliest windows, then juniors, then sophomores, with freshmen getting whatever remains. Within each tier, windows are randomized. Freshmen don't participate in the lottery — they are assigned directly with emails in late July."
- Accuracy: **Accurate** — correctly captures all three components of the answer

**Q3: What should I know about Professor Rodriguez's grading in CS 201?**
- Expected: 90-100=A, 80-89=B, 70-79=C; mid-60s exam average; curve on final grade; reading quizzes 15%; live lab demos
- System response: "Rodriguez uses a straight scale (90-100=A, 80-89=B, 70-79=C) but the class average hovers in the mid-60s. The curve applies to the final grade, not individual exams. Weekly reading quizzes make up 15% of the grade. Lab grades include a live demo where you must explain your code."
- Accuracy: **Accurate** — all key facts retrieved and presented clearly

**Q4: What is the best dining option for eating late at night on campus?**
- Expected: Northside Commons (open until 11pm, Late Night menu 10-11pm: grilled cheese, quesadillas, soups, soft-serve); food truck near library Thu-Sat 11pm-2am
- System response: "Northside Commons is the best late-night dining option — it's open until 11pm (the latest of any dining hall) and runs a dedicated Late Night menu from 10–11pm with grilled cheese, quesadillas, soups, and soft-serve ice cream. For after 11pm, there is a food truck near the library on Thursday through Saturday nights from 11pm to 2am that accepts meal swipes until midnight."
- Accuracy: **Accurate** — both options mentioned with correct details

**Q5: When should CS students apply for summer internships at large tech companies?**
- Expected: September-October of fall semester; FAANG companies close in October/November; Maria Gomez runs a session in late September
- System response: "Apply for large tech company internships in September–October of your fall semester, not spring. FAANG-adjacent companies open applications in August and close them by October or November. The CS career coordinator, Maria Gomez, runs an internship timing session each late September — her calendar is available on the CS department page."
- Accuracy: **Accurate** — timeline and coordinator contact both retrieved correctly

### Failure Case Analysis

**Identified Failure Mode: Cross-document synthesis for novel questions**

When asked: *"Which professor is best for students who want to go into machine learning?"*, the system retrieved chunks about CS 420 Machine Learning, Professor Chen's algorithms course, and general curriculum tips — but the retrieved chunks didn't contain a direct comparison across professors on this specific career path. The generated response gave a reasonable-sounding answer based on what Chen's algorithms course covers and the CS 420 machine learning elective, but it conflated course content with professor quality and didn't clearly attribute which professor teaches CS 420.

**Why it failed:** The question requires synthesizing information from the professor review documents, the curriculum guide, and the elective review section — three different documents with different types of content. No single chunk contains "Professor X is best for ML career goals," so the retrieval returns tangentially related chunks, and the LLM then synthesizes across them in ways that may not be accurate.

**Root cause:** The chunking strategy preserves content within each document well, but doesn't create any cross-document synthesis. Queries that require comparing entities across documents (e.g., professor A vs. professor B for a given goal) are a structural weakness of this RAG design. A potential fix would be to add document-level summaries as additional indexed chunks, or to implement a multi-hop retrieval strategy.

---

## Spec Reflection

**One way the spec helped:** Writing the evaluation plan questions in `planning.md` before any code forced me to think about what kinds of questions the system needed to handle, which directly shaped the document collection. When I noticed that Q5 (internship timing) required the system to retrieve content about a specific coordinator name and specific months, I made sure the `internship_and_career_tips.txt` document included those concrete details. Without the spec, I might have collected more general documents that would fail on specific factual questions.

**One way implementation diverged:** The `planning.md` chunking strategy section described a "paragraph-first" splitter, and I implemented exactly that in `src/chunk.py`. However, I discovered during testing that several documents used single-newline separators (not double) for list items and tips sections. The splitter treated these as one giant paragraph and then mechanically split them, occasionally cutting mid-tip. I updated the implementation to also split on single newlines when the resulting pieces were short (under 100 chars), which improved chunk quality for tip-list documents. This change is reflected in the current `src/chunk.py` but not in the original `planning.md` spec — a case where implementation testing revealed a gap in the spec.

---

## AI Usage

**Instance 1: Generating the ingestion and chunking scaffold**

I gave Claude this planning.md's Documents section, the Chunking Strategy section, and the pipeline diagram. I asked it to implement `src/ingest.py` and `src/chunk.py` matching the paragraph-aware 400/80 strategy. The generated code used `text.split("\n\n")` for paragraph splitting and a sliding window for mechanical splitting — correct in structure. I revised two things: (1) the overlap logic was adding overlap before the first chunk in a sequence, which padded it with irrelevant trailing text from the previous document; I fixed this to only apply overlap when there is actual preceding content. (2) The cleaning function didn't handle `&#39;` and `&quot;` entities; I added those cases after seeing them in my documents.

**Instance 2: Generating the Gradio interface**

I gave Claude the generation output format (`{answer, sources, chunks}`) and asked it to produce a Gradio Blocks interface with a question input, answer output, sources output, and a collapsible debug view for raw chunks. It produced a working Blocks layout, but used `gr.Accordion` with `open=True` as default, which meant the debug chunk view was always expanded and dominated the UI. I changed this to `open=False` so the interface presents cleanly by default without explaining the debug panel to users during a demo.

---

## Setup and Running

```bash
# 1. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate   # Mac/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up API key
cp .env.example .env
# Edit .env and add your Groq API key (free at console.groq.com)

# 4. Build the vector index (run once, or after changing documents)
python src/embed.py

# 5. Launch the web interface
python app.py
# Open http://localhost:7860

# Optional: run retrieval tests
python src/retrieve.py

# Optional: run the evaluation
python evaluate.py
```

---

## Project Structure

```
CodePath/
├── data/
│   └── raw/              # 11 source documents
├── src/
│   ├── ingest.py         # Document loading and cleaning
│   ├── chunk.py          # Paragraph-aware chunking
│   ├── embed.py          # Embedding + ChromaDB index builder
│   ├── retrieve.py       # Semantic retrieval function
│   ├── generate.py       # Grounded LLM generation via Groq
│   └── query.py          # End-to-end ask() pipeline
├── app.py                # Gradio web interface
├── evaluate.py           # 5-question evaluation runner
├── planning.md           # Design spec (written before implementation)
├── requirements.txt
├── .env.example
└── README.md
```
