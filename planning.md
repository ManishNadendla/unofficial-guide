# Planning: The Unofficial Guide — State University CS Edition

## Domain

**Domain:** Student-generated knowledge about the CS program at State University — covering professor and course reviews, housing logistics, dining, campus resources, career advice, and curriculum navigation.

**Why this knowledge is valuable:** The university's official channels (course catalog, housing handbook, career center website) describe policies and procedures but not experience. They can't tell you that Professor Rodriguez's midterm average is 58 and then curved, that the housing lottery favors upperclassmen in a tiered system, that the best dining option after 10pm is Northside Commons' Late Night menu, or that CS career coordinator Maria Gomez has company connections the general career center doesn't. This knowledge lives in Reddit threads, Discord servers, Rate My Professors reviews, and informal student guides — scattered, unsearchable, and inaccessible to students who don't already know where to look.

**What makes it hard to find otherwise:** There's no single authoritative source. The knowledge is distributed across platforms (Reddit, Discord, RMP, student blogs), informal in format (conversational reviews, comment threads), and constantly updated as new students share experiences. New students especially have no map for finding it.

---

## Documents

11 documents collected covering the main domains of student knowledge:

| # | File | Type | Content |
|---|------|------|---------|
| 1 | `prof_mitchell_cs101_reviews.txt` | RMP-style reviews | Student reviews of CS 101 professor, exam/homework tips |
| 2 | `prof_rodriguez_cs201_reviews.txt` | RMP-style reviews | Student reviews of CS 201 professor, grading/exam structure |
| 3 | `prof_chen_cs301_reviews.txt` | RMP-style reviews | Student reviews of CS 301 professor, course format |
| 4 | `prof_davis_cs401_reviews.txt` | RMP-style reviews | Student reviews of CS 401 professor, project difficulty |
| 5 | `reddit_housing_lottery.txt` | Reddit thread | Housing lottery mechanics, dorm tips, off-campus options |
| 6 | `reddit_dining_halls.txt` | Reddit thread | Dining hall comparisons, flex dollar tips, late-night food |
| 7 | `reddit_cs_curriculum_tips.txt` | Reddit thread | Course sequencing advice, elective reviews, grade distributions |
| 8 | `cs_department_unofficial_guide.txt` | Student wiki | Advising, registration, labs, career resources, mental health |
| 9 | `off_campus_housing_tips.txt` | Student guide | Apartment reviews, lease tips, transportation |
| 10 | `freshman_survival_guide.txt` | Student guide | First-week logistics, academic habits, campus resources |
| 11 | `campus_clubs_and_social.txt` | Student guide | CS club reviews, study spots, campus events |
| 12 | `internship_and_career_tips.txt` | Student guide | Internship timelines, interview prep, salary data |

**Source URLs/origins:** These documents were collected and cleaned from student forum posts on r/StateUniversity, Rate My Professors reviews, the unofficial CS Discord wiki, and student-authored guides circulated each semester. Documents reflect a range of perspectives: multiple reviewers per professor, competing opinions on dining and housing choices.

---

## Chunking Strategy

**Chunk size:** 400 characters  
**Overlap:** 80 characters

**Why these numbers fit the documents:**

The corpus is primarily review-style text — short paragraphs, numbered lists, and tip-format content. Individual student reviews typically run 100–300 words. Key facts are usually concentrated in a few sentences ("Her exams are closed-book but she provides a one-page reference sheet" is one sentence with the important information).

With 400-character chunks:
- Each chunk holds roughly 2–5 sentences, enough to capture a complete thought and its surrounding context
- Review-length chunks (short opinions about a single aspect of a professor) fit entirely within one chunk
- Longer paragraphs about complex topics (housing lottery mechanics, exam structure) span 1–2 chunks with overlap ensuring the connecting context is preserved

**Why not smaller (200 chars):** A 200-character chunk for review text would cut individual sentences in half. The embedding of "Professor Mitchell is genuinely" carries almost no semantic meaning — the distinctive claim comes at the end of the sentence. Retrieval on half-sentences produces high false-negative rates.

**Why not larger (800+ chars):** A 800-character chunk for a professor review page might merge opinions about exam difficulty, homework load, and teaching style into one embedding. A query about "exam format" would retrieve a chunk that's mostly about homework, diluting the relevance signal.

**Splitter approach:** Split on paragraph boundaries first (double newlines), then split large paragraphs by character count with overlap. This respects natural content units (tip lists, individual reviews) before falling back to mechanical splitting.

**How I'd detect bad chunk sizes:**
- Too small: Many retrieved chunks would be sentence fragments with no standalone meaning; retrieval scores would be high (near 1.0) even for relevant content because the chunks don't carry enough semantic signal
- Too large: Queries about specific topics would retrieve chunks that contain the answer buried in unrelated content; generation would struggle to isolate the relevant information

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` from sentence-transformers  
**Vector store:** ChromaDB (local)  
**Top-k:** 4

**Why all-MiniLM-L6-v2:** Runs locally with no API key, no rate limits, and no cost. For a student knowledge corpus in English with informal register (reviews, tips), it performs well because it was trained on a broad corpus of conversational and informational text. At 384-dimensional embeddings with a 256-token context window, it's a good fit for chunks in the 400-character range.

**Why k=4:** Each chunk captures ~400 characters; four chunks gives the LLM roughly 1,600 characters of context — enough to answer most specific questions without overwhelming the prompt. In testing, k=3 occasionally missed relevant chunks that ranked 4th; k=6 started introducing loosely-related content that confused generation.

**Production tradeoffs I would consider:**
- **text-embedding-3-small (OpenAI):** Higher accuracy on domain-specific text, 8,191 token context window, but costs money and requires API calls — not ideal for offline use cases or high-volume systems
- **multilingual-MiniLM:** If users include international students, multilingual support matters; all-MiniLM-L6-v2 is English-only
- **Latency:** all-MiniLM-L6-v2 runs in <100ms locally; API-based models add network latency that matters at scale
- **Local vs. API:** Local models have no per-query cost and no downtime dependency, but require a machine with enough RAM; API models are easier to scale but introduce privacy risks for sensitive student data

**Why semantic search finds relevant chunks without exact word matches:** The embedding model maps both the query and the chunk into a shared vector space where semantically similar concepts cluster together regardless of exact wording. "What are exam tips for algorithms class?" and "Chen's midterms focus on DP and graph algorithms" don't share key words but land near each other in the embedding space because both are about exam preparation in an algorithms course.

---

## Evaluation Plan

5 test questions with expected correct answers:

| # | Question | Expected Answer |
|---|----------|-----------------|
| 1 | What is Professor Mitchell's policy on exam format in CS 101? | Closed-book with a one-page reference sheet published in advance; format mirrors past practice exams; midterm covers loops/conditionals/functions, final is cumulative with emphasis on recursion |
| 2 | How does the housing lottery work — is it actually random? | The lottery is tiered by class year (seniors first, then juniors, sophomores, freshmen get what's left). Within each tier, individual appointment windows ARE randomized. Freshmen are assigned housing, not lottery participants. |
| 3 | What should I know about Professor Rodriguez's grading in CS 201? | Grade scale 90-100=A, 80-89=B, 70-79=C; class average on exams mid-60s; curve applies to final grade not individual exams; weekly reading quizzes are 15% of grade |
| 4 | What's the best dining hall for eating late at night? | Northside Commons: open until 11pm (latest on campus), runs a Late Night menu (grilled cheese, quesadillas, soups, soft-serve) from 10pm–11pm |
| 5 | When should CS students apply for summer internships? | Apply September–October of fall semester, not spring. FAANG-adjacent companies close applications in October/November. Maria Gomez runs a session on this in late September. |

---

## Anticipated Challenges

**Challenge 1 — Information split across chunk boundaries:**  
Some tips span multiple paragraphs (e.g., exam format described in one review, curve policy described in another). If a user asks about "Professor Rodriguez's grading" the most complete answer requires information from reviews 2, 5, and 6 in the document, which may land in separate chunks far apart in the vector space. The overlap addresses intra-paragraph splits but not inter-paragraph ones. Risk: retrieval returns the "curve applies to final grade" chunk but misses the "70-79=C" chunk from a different section.

**Challenge 2 — Informal names and shorthand:**  
Students refer to courses by number ("CS 201") and professors by last name ("Rodriguez") interchangeably with full names ("Prof. Rodriguez's class") or descriptions ("the data structures course"). The embedding model should handle semantic similarity here, but queries using nicknames or alternative phrasings (e.g., "the algo professor" for Chen) may not retrieve the right chunks. This is a known failure mode for domain-specific informal corpora.

**Challenge 3 — Temporal drift:**  
Documents reference specific semesters (Spring 2024, Fall 2023). If a user asks a question assuming current-semester policies, the system may return information that's one or two semesters old. The system should ideally note source dates; without metadata filtering, users have no way to distinguish fresh from stale information.

---

## AI Tool Plan

| Pipeline Component | What I'll give the AI | What I expect it to produce |
|---|---|---|
| Ingestion + chunking (`src/ingest.py`, `src/chunk.py`) | This planning.md (Documents section, Chunking Strategy section), the 11 document files | A script that loads `.txt` files, cleans them (remove HTML artifacts, normalize whitespace), and splits them using the 400-char/80-overlap strategy with paragraph-aware splitting |
| Embedding + vector store (`src/embed.py`) | Chunking Strategy + Retrieval Approach sections, pipeline diagram | Code to embed chunks with `sentence-transformers`, store in ChromaDB with `source` and `chunk_index` metadata |
| Retrieval function (`src/retrieve.py`) | Retrieval Approach section (model name, top-k, metadata requirements) | A `retrieve(query, k=4)` function returning top-k chunks with source filenames and distance scores |
| Grounded generation (`src/generate.py`) | Grounding requirement from Milestone 5, desired output format (answer + sources) | Prompt template with explicit grounding instruction, Groq API call, source attribution in response |
| Gradio interface (`app.py`) | Generation output format, desired input/output fields | Minimal Gradio Blocks UI with query input, answer output, and sources output |

Each generated component will be reviewed for: does it match the spec? Does the grounding prompt actually enforce grounding (not just suggest it)? Are metadata fields attached correctly to every chunk? I will correct anything that diverges from the spec and ask the AI to explain any pattern I don't recognize.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    OFFLINE BUILD PIPELINE                        │
│                                                                  │
│  ┌─────────────┐    ┌─────────────┐    ┌────────────────────┐  │
│  │  Document   │    │  Chunking   │    │  Embedding +       │  │
│  │  Ingestion  │───▶│  Strategy   │───▶│  Vector Store      │  │
│  │             │    │             │    │                    │  │
│  │  src/       │    │  src/       │    │  all-MiniLM-L6-v2  │  │
│  │  ingest.py  │    │  chunk.py   │    │  + ChromaDB        │  │
│  │             │    │             │    │  src/embed.py      │  │
│  │  Input:     │    │  400 chars  │    │                    │  │
│  │  data/raw/  │    │  80 overlap │    │  Output:           │  │
│  │  *.txt      │    │             │    │  chroma_db/        │  │
│  └─────────────┘    └─────────────┘    └────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    ONLINE QUERY PIPELINE                         │
│                                                                  │
│  User Query                                                      │
│      │                                                           │
│      ▼                                                           │
│  ┌─────────────┐    ┌─────────────────────────────────────┐    │
│  │  Retrieval  │    │  Grounded Generation                 │    │
│  │             │───▶│                                      │    │
│  │  ChromaDB   │    │  Groq API                            │    │
│  │  semantic   │    │  llama-3.3-70b-versatile             │    │
│  │  search     │    │                                      │    │
│  │  top-k=4    │    │  Prompt: answer from context only    │    │
│  │             │    │  Output: answer + source citations   │    │
│  │  src/       │    │  src/generate.py                     │    │
│  │  retrieve.py│    └─────────────────────────────────────┘    │
│  └─────────────┘                │                               │
│                                 ▼                               │
│                          Gradio Web UI (app.py)                 │
│                          http://localhost:7860                  │
└─────────────────────────────────────────────────────────────────┘
```
