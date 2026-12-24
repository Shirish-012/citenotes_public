# Results and experiments

[Back to the overview](../README.md) · [How it works](how-it-works.md) · [Parameters](parameters.md)

Measured on 23 Dec 2026. The numbers behind the charts are in [data/](../data).

- [The held-out exam](#the-held-out-exam)
- [The experiments](#the-experiments)
- [Limits](#limits)

## The held-out exam

### Method

- **Questions:** 102, on the lecture notes of two MIT OpenCourseWare courses. The notes can answer 85 and can't answer 17.
- **Written last.** A script picked passages at random after the settings were final, and an AI (Claude) wrote one question for each, without running any search. For the 17 the notes can't answer, a search confirmed that the topic never comes up.
- **Locked first.** The questions and the rules were committed before the first run. Nothing changed after it.
- **Answered once** by each system, with the same AI model (DeepSeek V3.2).
- **Graded by a different AI,** [gpt-oss-120b](https://huggingface.co/openai/gpt-oss-120b): correct counts as 1, partly correct as a half. A refusal counts as wrong when the notes have the answer.
- **Intervals** are 95% bootstrap intervals, and differences are measured question by question. A lead counts only if its interval leaves out zero.

### Correct answers

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../charts/exam-answers-dark.svg">
  <img alt="Correct answers: AI alone 60.6%, simple RAG 84.7%, CiteNotes 88.8%" src="../charts/exam-answers-light.svg" width="640">
</picture>

| System | Score (95% interval) | Fully right | Partly | Wrong | Refused | CiteNotes is ahead by |
| --- | --- | --- | --- | --- | --- | --- |
| AI alone | 60.6% (51.8 – 69.4) | 41 | 21 | 23 | 0 | **+28.2 points (+17.6 to +38.2)** |
| Simple RAG | 84.7% (77.1 – 91.8) | 70 | 4 | 5 | 6 | +4.1 (−3.5 to +12.4), could be chance |
| **CiteNotes** | **88.8% (82.4 – 94.7)** | **72** | **7** | **3** | **3** | |

### By type of question

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../charts/exam-types-dark.svg">
  <img alt="One passage: AI alone 65.7%, simple RAG 88.1%, CiteNotes 90.3%. Two passages: 41.7%, 72.2%, 83.3%" src="../charts/exam-types-light.svg" width="640">
</picture>

Only 18 questions need two passages, so treat that group as a hint.

### Finding the right passage

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../charts/exam-search-dark.svg">
  <img alt="Evidence that reached the AI: simple RAG 80.0%, CiteNotes 87.6%. Top 5: 83.5% and 91.8%. Ranked first: 55.3% and 67.1%" src="../charts/exam-search-light.svg" width="640">
</picture>

| Measure | Simple RAG | CiteNotes | Difference (95% interval) |
| --- | --- | --- | --- |
| Needed evidence that reached the AI | 80.0% | 87.6% | +7.6 (−1.2 to +16.5) |
| Right passage in the top 5 | 83.5% | 91.8% | +8.2 (0.0 to +16.5) |
| Right passage ranked first | 55.3% | 67.1% | +11.8 (−2.4 to +25.9) |
| MRR@10 (1 means always first) | 0.69 | 0.77 | +0.09 (−0.02 to +0.19) |

CiteNotes led on every search measure, but none of these leads is conclusive.

**Finding the passage decides the answer.** When all the evidence was found (70 questions), CiteNotes scored 95.7%. When some was missing (15 questions), it scored 56.7%.

### With the same amount of text

CiteNotes sends the AI more text than simple RAG. To separate the two effects, vector search alone was given the same piece size and the same 6 passages. It found 84.1% of the evidence, against 87.6% for CiteNotes (+3.5, −3.5 to +11.2). Its MRR@10 was 0.66 against 0.77 (+0.12, +0.05 to +0.19). So keyword search and reranking mainly put the right passage higher up. This wasn't the main comparison, so it's a lead and not a proof.

### Citations and refusals

| Measure | Simple RAG | CiteNotes |
| --- | --- | --- |
| Claims supported by the cited passage | 88.4% | 89.7% |
| Answers with at least one unsupported claim | 25.0% | 17.9% |
| Cited pages that hold the expected evidence | 81.7% | 85.6% |
| Refused when the notes lack the answer | 16 of 17 | 15 of 17 |
| Refused although the notes have the answer | 6 of 85 | 3 of 85 |

### Cost and speed

An answer cost $0.0021 on average, against $0.0015 for simple RAG. The median answer took 2.4 seconds after 0.7 seconds of search. These times are from a laptop, not the live site.

## The experiments

57 runs chose the settings, on 34 practice questions that aren't in the exam. The score is the share of the needed evidence that reached the AI. A change was adopted if it raised that by at least 2 points, or saved time without losing more than 1 point. Ties went to the simpler option.

These scores are optimistic, because the settings were picked on the same questions.

### 1. How to split the pages

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../charts/splitting-dark.svg">
  <img alt="Fixed-size pieces of 480 tokens scored highest at 95.6%. Splitting by heading scored 82.4% to 89.7%" src="../charts/splitting-light.svg" width="640">
</picture>

A first round of 24 settings with vector search alone ranged from 70.6% to 86.8% with no clear pattern ([all rows](../data/e1-splitting-vector-only.csv)). A second round of 18 used the full pipeline:

| Method | Size | Section title added | Evidence that reached the AI (95% interval) | MRR@10 |
| --- | --- | --- | --- | --- |
| Fixed size | 200 | No | 89.7% (80.9 – 97.1) | 0.77 |
| Fixed size | 200 | Yes | 88.2% (77.9 – 97.1) | 0.77 |
| Fixed size | 350 | No | 91.2% (82.4 – 98.5) | 0.71 |
| Fixed size | 350 | Yes | 94.1% (86.8 – 100.0) | 0.72 |
| **Fixed size** | **480** | **No** | **95.6% (89.7 – 100.0)** | 0.75 |
| Fixed size | 480 | Yes | 95.6% (89.7 – 100.0) | 0.76 |
| By paragraph | 200 | No | 83.8% (72.1 – 94.1) | 0.72 |
| By paragraph | 200 | Yes | 89.7% (80.9 – 97.1) | 0.72 |
| By paragraph | 350 | No | 91.2% (82.4 – 98.5) | 0.72 |
| By paragraph | 350 | Yes | 91.2% (82.4 – 98.5) | 0.68 |
| By paragraph | 480 | No | 88.2% (77.9 – 97.1) | 0.74 |
| By paragraph | 480 | Yes | 88.2% (77.9 – 97.1) | 0.74 |
| By heading | 200 | No | 82.4% (70.6 – 92.6) | 0.71 |
| By heading | 200 | Yes | 83.8% (72.1 – 94.1) | 0.73 |
| By heading | 350 | No | 89.7% (79.4 – 97.1) | 0.70 |
| By heading | 350 | Yes | 86.8% (76.5 – 95.6) | 0.70 |
| By heading | 480 | No | 88.2% (77.9 – 97.1) | 0.70 |
| By heading | 480 | Yes | 85.3% (73.5 – 95.6) | 0.71 |

Splitting by heading was expected to win and didn't. Its pieces come out shorter, so six of them carry less text.

### 2. Embedding model

| Model | Evidence that reached the AI (95% interval) | MRR@10 |
| --- | --- | --- |
| **bge-base**, 768 dimensions | 85.3% (73.5 – 95.6) | 0.70 |
| bge-small, 384 dimensions | 83.8% (72.1 – 94.1) | 0.69 |
| nomic-embed-text-v1.5, 768 dimensions | 86.8% (75.0 – 97.1) | 0.68 |

nomic's gain was under the 2-point rule and its files are larger, so bge-base stayed.

### 3. Kind of search

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../charts/search-steps-dark.svg">
  <img alt="By meaning 85.3%, by keyword 88.2%, both 91.2%, both then reranked 95.6%" src="../charts/search-steps-light.svg" width="640">
</picture>

| Search | Evidence that reached the AI (95% interval) | MRR@10 |
| --- | --- | --- |
| By meaning | 85.3% (73.5 – 95.6) | 0.70 |
| By keyword | 88.2% (77.9 – 97.1) | 0.61 |
| Both, 20 each, k = 20 | 91.2% (82.4 – 98.5) | 0.79 |
| **Both, 20 each, k = 60** | 91.2% (82.4 – 98.5) | 0.79 |
| Both, 40 each, k = 20 | 91.2% (82.4 – 98.5) | 0.79 |
| Both, 40 each, k = 60 | 91.2% (82.4 – 98.5) | 0.79 |

All four combined settings found the same evidence, so the smallest one was kept.

### 4. Reranking

| Reranker, pieces read | Evidence that reached the AI (95% interval) | MRR@10 | Time per search |
| --- | --- | --- | --- |
| None | 91.2% (82.4 – 98.5) | 0.79 | 0.02 s |
| **MiniLM, 20** | 95.6% (89.7 – 100.0) | 0.76 | 0.76 s |
| MiniLM, 30 | 95.6% (89.7 – 100.0) | 0.75 | 1.06 s |
| MiniLM, 50 | 95.6% (89.7 – 100.0) | 0.75 | 1.13 s |
| bge-reranker-base, 20 | 95.6% (89.7 – 100.0) | 0.79 | 4.56 s |
| bge-reranker-base, 30 | 95.6% (89.7 – 100.0) | 0.79 | 6.63 s |

Both models found the same evidence, and the smaller one was about six times faster. It ranks slightly worse than no reranking on MRR, but gets more of the evidence into the six passages. Times are from a busy laptop, so only the comparison means anything.

## Limits

- **No person has checked the grades.** A second AI graded 36 answers without seeing the system or the first grade, and agreed on 31 (Cohen's κ 0.65).
- **The exam is about these notes.** An AI without them is bound to miss some questions. The gap shows what the notes add, not how much the AI knows.
- **It can still get citations wrong.** On 2 of the 17 questions the notes don't cover, CiteNotes answered from the AI's own knowledge and attached a citation that didn't support it.
- **Two courses, typed notes only.** The exam has no scans or handwriting, and the questions come from the same files the settings were tuned on.
- **An AI wrote the questions** from the notes, which can make them easier to find than a real student's.
- **Small numbers.** Even with 85 questions, a gap under about 8 points can't be told from chance.
