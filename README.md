# CiteNotes

**Ask questions about your own course notes and get answers that cite the exact page.**

### [Try the live demo](https://citenotes.vercel.app/demo) · [Website](https://citenotes.vercel.app) · [Benchmark page](https://citenotes.vercel.app/benchmark)

The demo needs no sign-in. It runs on two MIT OpenCourseWare courses.

[![CiteNotes answering a question, with the cited passage highlighted in the PDF](images/citenotes-answer.png)](https://citenotes.vercel.app/demo)

CiteNotes is a retrieval-augmented generation (RAG) study assistant. You upload notes, slides or scans. It finds the passages that matter, writes an answer from them, and cites the page behind each point. When the notes don't cover something, it's built to say so.

This repository explains how it works: the pipeline, every parameter, the experiments behind them and the results. The application's source code is private.

## Results

102 new questions, written after the settings were final and locked before any system saw them. Each system answered them once. The same AI model writes the answers in all three, so the difference comes from the pipeline.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/exam-answers-dark.svg">
  <img alt="Correct answers on 85 questions: AI alone 60.6%, simple RAG 84.7%, CiteNotes 88.8%" src="charts/exam-answers-light.svg" width="640">
</picture>

| System | Correct answers (95% interval) | CiteNotes is ahead by |
| --- | --- | --- |
| The AI alone, without the notes | 60.6% (51.8 – 69.4) | **+28.2 points (+17.6 to +38.2)** |
| Simple RAG: vector search, top 5 | 84.7% (77.1 – 91.8) | +4.1 points (−3.5 to +12.4), could be chance |
| **CiteNotes** | **88.8% (82.4 – 94.7)** | |

- **Against the AI alone, the gain is clear.** CiteNotes was fully right on 37 questions the AI alone wasn't, and the reverse happened on 6.
- **Against simple RAG, it isn't proven.** CiteNotes scored higher, but the interval includes zero. Most of the gain comes from having the notes at all.
- **These scores are AI-graded.** An AI wrote the questions, another graded the answers, and no person has checked the grades yet.

All metrics, the method and the limits are in [Results and experiments](docs/results.md).

## The pipeline

```mermaid
flowchart TB
    subgraph upload["When you upload a file"]
        direction LR
        F["PDF, PPTX, DOCX,<br/>JPG, PNG"] --> R["Read the text<br/>OCR for scans"]
        R --> C["Split<br/>480 tokens, 50 overlap"]
        C --> E["Embed<br/>bge-base, 768 dims"]
        E --> D[("Postgres<br/>+ pgvector")]
    end
    subgraph ask["When you ask a question"]
        direction LR
        Q["Question"] --> S1["Search by meaning<br/>top 20"]
        Q --> S2["Search by keyword<br/>top 20"]
        S1 --> M["Merge<br/>RRF, k = 60"]
        S2 --> M
        M --> K["Rerank<br/>MiniLM, keep 6"]
        K --> G["Answer<br/>DeepSeek V3.2"]
        G --> V["Check citations<br/>find the page"]
    end
    upload --> ask
```

Each step is explained in [How it works](docs/how-it-works.md).

## Main parameters

| Step | Setting | Value |
| --- | --- | --- |
| Splitting | Piece size, overlap | 480 tokens, 50 tokens |
| Embedding | Model, dimensions | [bge-base-en-v1.5](https://huggingface.co/BAAI/bge-base-en-v1.5), 768 |
| Search | Mode | Hybrid: vector and full-text |
| Search | Results from each | 20 |
| Merging | Method, k | [Reciprocal rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf), 60 |
| Reranking | Model, passages kept | [ms-marco-MiniLM-L-6-v2](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2), 6 of 20 |
| Context | Most text sent to the AI | 4,000 tokens |
| Answering | Model, temperature | [DeepSeek V3.2](https://huggingface.co/deepseek-ai/DeepSeek-V3.2), 0.1 |

The full list, with the reason for each choice, is in [Parameters](docs/parameters.md).

## How the settings were chosen

57 runs on 34 practice questions. Each score is the share of the needed evidence that reached the AI.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/search-steps-dark.svg">
  <img alt="Evidence that reached the AI: by meaning 85.3%, by keyword 88.2%, both merged 91.2%, both then reranked 95.6%" src="charts/search-steps-light.svg" width="640">
</picture>

Searching both ways beat either one alone, and reranking added more. The steps are small and their intervals overlap, so they guided the choice rather than proving it. These practice scores are also optimistic, because the settings were picked on the same questions. On the exam, the same measure was 87.6%.

## Built with

| Part | Tools |
| --- | --- |
| Website | [Next.js](https://nextjs.org), [React](https://react.dev), TypeScript, [Tailwind CSS](https://tailwindcss.com), [PDF.js](https://mozilla.github.io/pdf.js/) |
| API | [FastAPI](https://fastapi.tiangolo.com), Python 3.12, SQLAlchemy, Docker |
| Data and sign-in | [Supabase](https://supabase.com): Postgres with [pgvector](https://github.com/pgvector/pgvector), file storage, Google sign-in |
| AI models | [DeepSeek V3.2](https://huggingface.co/deepseek-ai/DeepSeek-V3.2) and [Qwen3-VL](https://huggingface.co/Qwen/Qwen3-VL-235B-A22B-Instruct) on [Amazon Bedrock](https://aws.amazon.com/bedrock/) |
| Local models | bge-base and MiniLM through [fastembed](https://github.com/qdrant/fastembed), [Tesseract](https://github.com/tesseract-ocr/tesseract) OCR |
| Documents | [pypdfium2](https://github.com/pypdfium2-team/pypdfium2), [LibreOffice](https://www.libreoffice.org) |
| Hosting | [Vercel](https://vercel.com), for the website and the API container |
| Testing | [pytest](https://docs.pytest.org), [Vitest](https://vitest.dev), [Playwright](https://playwright.dev), GitHub Actions |

551 automated tests cover the server (465), the website (65) and full browser flows (21).

## In this repository

| Page | What's in it |
| --- | --- |
| [How it works](docs/how-it-works.md) | Every pipeline step, the architecture, and how data and spending are protected |
| [Parameters](docs/parameters.md) | Every setting, its value and why |
| [Results and experiments](docs/results.md) | The exam, all metrics, all five experiments, and the limits |
| [data/](data) | The scores behind every chart, as CSV |
| [charts/](charts) | The charts and the script that draws them |

## Credits

The demo and the benchmark use lecture notes from MIT OpenCourseWare, under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). MIT doesn't endorse this project.

- Samuel Madden, Robert Morris, Michael Stonebraker and Carlo Curino. [*6.830 Database Systems*](https://ocw.mit.edu/courses/6-830-database-systems-fall-2010/), Fall 2010.
- Frans Kaashoek. [*6.828 Operating System Engineering*](https://ocw.mit.edu/courses/6-828-operating-system-engineering-fall-2012/), Fall 2012.
