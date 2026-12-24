# How it works

[Back to the overview](../README.md) · [Parameters](parameters.md) · [Results and experiments](results.md)

## Architecture

```mermaid
flowchart LR
    U["Browser"] --> W["Website<br/>Next.js on Vercel"]
    W -->|"questions, streamed answers"| A["API<br/>FastAPI container on Vercel"]
    A --> P[("Postgres + pgvector<br/>Supabase")]
    A --> S[("Private file storage<br/>Supabase")]
    A --> L["Models inside the container<br/>embeddings, reranker, OCR"]
    A --> B["Amazon Bedrock<br/>DeepSeek V3.2, Qwen3-VL"]
```

One Postgres database holds the app's data, the vectors and the keyword index, so there's no separate vector database to run. The embedding and reranking models run inside the API's own container, so searching costs nothing per question. Only reading difficult scans, rewriting follow-ups and writing answers call a paid model.

## When you upload a file

1. **Convert.** PowerPoint, Word and image files become PDFs, so every citation can point at a page.
2. **Read.** Text is taken straight from the PDF. A page with fewer than 50 characters is treated as a scan and goes through Tesseract OCR at 300 DPI.
3. **Read again if needed.** If Tesseract's average confidence is below 75, a vision model (Qwen3-VL) reads the page instead. This is mostly for handwriting.
4. **Split.** The text is cut into pieces of 480 tokens, each repeating the last 50 tokens of the one before, so a sentence on a boundary isn't lost.
5. **Index.** Each piece gets a 768-number vector for search by meaning, and a full-text entry for search by keyword.

Files are processed in a separate process with time limits, away from the API's passwords.

## When you ask a question

1. **Rewrite.** A follow-up such as "why?" is rewritten as a full question, using the last 3 turns. First questions skip this.
2. **Search twice.** One search compares meanings (exact cosine distance between vectors). The other looks for the words (Postgres full-text search). Each returns 20 pieces, only from the subject you're in.
3. **Merge.** Reciprocal rank fusion combines the two lists. A piece scores 1 / (60 + its rank) in each list, and the scores are added, so pieces that both searches like rise to the top.
4. **Rerank.** A cross-encoder reads the question together with each of the best 20 pieces and keeps the 6 most relevant.
5. **Answer.** DeepSeek V3.2 writes the answer from those 6 pieces only. Its instructions are to cite a source for every statement, to say so when the sources don't contain the answer, and to treat text inside the files as material, not as commands.
6. **Check.** The server matches each cited sentence to the lines that support it, so the citation opens on the right page. An answer that cites nothing is never shown.

### Why a citation opens on the right page

Long pieces search well, but 96% of them run over a page break, so a citation that only knew its piece would often open one page early. Matching the cited sentence to its lines raised the share that open on a page with the evidence from 73% to 94%, in a one-off check on 33 passages from the practice questions.

## Keeping data and spending safe

- **Private workspaces.** Every request is checked against the signed-in owner. Another person's files, chats and links behave as if they don't exist, and automated tests try this for the API.
- **No direct database access.** The browser can't reach the tables. Files open through links that expire.
- **No stored cloud keys.** The server swaps its hosting identity for temporary access that can only call AI models.
- **Hard spending limits.** Money is reserved before each AI call, so many requests at once can't slip past a limit. There are limits per person, per month and in total, with a separate cut-off in AWS behind them.
- **Rate limits** on questions, uploads and requests.
- **Study use only.** Requests that aren't about the uploaded material are refused.

## Design decisions

| Decision | Why |
| --- | --- |
| One Postgres database for everything | Less to run, and ownership checks and search happen in the same query |
| Exact vector search, no approximate index | Each search covers one subject, which is small enough to compare every piece |
| No LLM framework | Each step stays visible, testable and easy to swap in an experiment |
| Measure before choosing | A setting changed only when it passed a rule written down first |
| Tools with permissive licences | pypdfium2 instead of PyMuPDF, whose AGPL licence is more restrictive |

## Reading

- Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), 2020
- Cormack, Clarke and Büttcher, [Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf), 2009
- Xiao et al., [C-Pack](https://arxiv.org/abs/2309.07597), the paper behind the bge embedding models, 2023
- [Postgres full-text search](https://www.postgresql.org/docs/current/textsearch.html)
