# Retrieval: vector vs hybrid (top-4, 31 chunks)

| Set | Mode | recall@1 | recall@4 | MRR |
|---|---|---|---|---|
| standard (n=37) | vector | 83.8% | 97.3% | 0.90 |
| standard (n=37) | hybrid | 91.9% | 100.0% | 0.96 |
| hard (typos, slang, French) (n=30) | vector | 70.0% | 76.7% | 0.73 |
| hard (typos, slang, French) (n=30) | hybrid | 73.3% | 80.0% | 0.76 |

Unanswerable questions that still retrieved chunks: vector 4/4, hybrid 4/4. Distance thresholds cannot separate them, so the Info agent prompt + Evaluator are what produce "I don't know".

Caveat: the same person wrote the documents and these questions (vocabulary overlap). A fair held-out set should be written by someone who has not read the documents.
