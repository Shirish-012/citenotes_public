# Parameters

[Back to the overview](../README.md) · [How it works](how-it-works.md) · [Results and experiments](results.md)

These are the settings of the live site, as of 24 Dec 2026. "Tested" means an experiment compared it with other values. The rest are sensible defaults that weren't compared.

## Reading files

| Parameter | Value | Why |
| --- | --- | --- |
| A page counts as a scan below | 50 characters of text | Default |
| Rendering for OCR | 300 DPI | Default |
| OCR language | English | The courses are in English |
| Vision model used below | 75 average confidence | Raised after badly read handwriting was being accepted |
| Vision model | [Qwen3-VL 235B](https://huggingface.co/Qwen/Qwen3-VL-235B-A22B-Instruct) | Reads handwriting that Tesseract can't |
| Most vision pages per file | 30 | Limits the cost of one upload |

## Splitting

| Parameter | Value | Why |
| --- | --- | --- |
| Method | Fixed size | **Tested.** Beat splitting by paragraph and by heading in the full pipeline |
| Size | 480 tokens | **Tested** against 200 and 350 |
| Overlap | 50 tokens | **Tested** against 0 in vector-only search, with no clear winner |
| Section title added to each piece | No | **Tested.** It made no difference at this size |

## Embedding

| Parameter | Value | Why |
| --- | --- | --- |
| Model | [bge-base-en-v1.5](https://huggingface.co/BAAI/bge-base-en-v1.5) | **Tested** against bge-small and nomic-embed-text |
| Dimensions | 768 | Set by the model |
| Longest input | 512 tokens | Set by the model, which is why pieces stop at 480 |
| Text added before a question | "Represent this sentence for searching relevant passages: " | Recommended by the model's authors |

## Search and reranking

| Parameter | Value | Why |
| --- | --- | --- |
| Mode | Hybrid | **Tested** against meaning only and keyword only |
| Results from each search | 20 | **Tested.** 40 found the same evidence |
| RRF k | 60 | **Tested.** 20 gave the same scores |
| Vector search | Exact cosine | One subject is small enough to compare every piece |
| Reranker | [ms-marco-MiniLM-L-6-v2](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2) | **Tested** against none and bge-reranker-base |
| Pieces reranked | 20 | **Tested.** 30 and 50 were no better, and slower |

## Answering

| Parameter | Value | Why |
| --- | --- | --- |
| Passages given to the AI | 6 | Default |
| Most source text | 4,000 tokens | Room for 6 full pieces |
| Earlier turns used to rewrite a follow-up | 3 | Default |
| Model | [DeepSeek V3.2](https://huggingface.co/deepseek-ai/DeepSeek-V3.2) on Amazon Bedrock | Available on the project's AWS account, at a low price |
| Temperature | 0.1 | Keeps answers close to the sources and repeatable |
| Longest answer | 2,048 tokens | Default |

## Cost

| Model | Input, per million tokens | Output, per million tokens |
| --- | --- | --- |
| DeepSeek V3.2 | $0.62 | $1.85 |
| Qwen3-VL 235B | $0.53 | $2.66 |

AWS list prices in us-east-1 on 23 Dec 2026. On the exam, an answer cost $0.0021 on average.

## The simple RAG it's compared with

| Setting | Simple RAG | CiteNotes |
| --- | --- | --- |
| Pieces | 350 tokens, no overlap | 480 tokens, 50 overlap |
| Search | By meaning | By meaning and by keyword, merged |
| Reranking | None | MiniLM on the top 20 |
| Passages given to the AI | 5 | 6 |
| Embedding model | bge-base | bge-base |
| Answer model and instructions | The same | The same |

CiteNotes sends the AI more text, so part of its lead can come from that. The [same-text comparison](results.md#with-the-same-amount-of-text) separates the two.
