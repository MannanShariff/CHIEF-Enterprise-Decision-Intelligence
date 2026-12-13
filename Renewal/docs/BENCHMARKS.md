# Measured performance

Measured locally with `python scripts/benchmark.py` on Windows 11, Python 3.12.7, AMD64 Family 23 Model 104. Each row includes JSONL loading, answering all questions, and writing output to a temporary file. Peak is measured with `tracemalloc`, so it is **Python allocation peak**, not total process RSS. Changed question latency includes applying an access revocation and re-answering the opening question. One run per row; short run variation is expected. Both modes share the same reasoning code.

| People | Approach | Full seconds | Python peak MiB | Changed question ms | Checker |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1,000 | Scan | 0.5389 | 2.669 | 0.1114 | 20/20 |
| 1,000 | Indexed | 0.4298 | 2.866 | 0.0654 | 20/20 |
| 10,000 | Scan | 16.5905 | 25.754 | 0.2745 | 20/20 |
| 10,000 | Indexed | 7.3551 | 28.263 | 0.0583 | 20/20 |

The indexed speedup was 1.25x on pilot and 2.26x on rollout. The index uses more Python memory to reduce repeated scans. The update latency benchmark is a revocation, so it is an example update cost rather than a guarantee for all event types.

The official checker reported 605/605 pilot groups and 6005/6005 rollout groups. No external API calls were made; external cost was zero.
