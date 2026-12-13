# Team submission · Are the 12 buses booked?

**Team** CHIEF (Mannan Shariff)   **Members** Mannan Shariff

## How to reproduce the result

Python 3.9+ standard library only. From this directory, run `python starter.py path/to/renewal > answer.jsonl` for a fresh folder. Run `python starter.py data/1000/renewal > pilot.jsonl` and `python starter.py data/10000/renewal > rollout.jsonl` for the supplied data. Check with `python check.py renewal 1000 pilot.jsonl` and `python check.py renewal 10000 rollout.jsonl`.

Included outputs: `pilot.jsonl` and `rollout.jsonl`. Official checker results: pilot 605/605 groups, 121/121 questions, 20/20; rollout 6005/6005 groups, 1201/1201 questions, 20/20. External model, API calls, and external cost: none, zero, zero.

Optional product: `product_api.py` serves the React dashboard from `frontend/dist` after `.\setup.ps1`. Start with `.\start.ps1`; open the printed localhost URL. The optional Gemini prose layer is configured in the ignored `.env`, uses sanitized synthetic categories only, and falls back locally. No live model request was made during development. The default model is `gemini-3.5-flash-lite`; availability for the participant's key remains untested. Product setup, limits, and API details are in `docs/PRODUCT.md`.

## One decision in plain English

At question `x29e267e6f08b`, 16:12 IST, Leena asked if 12 buses were secured and what to do. No valid booking receipt existed. Arjun still owned the task and the 15:30 promise was overdue. The signed source `xe0bab9171b00` and rider `xf193cf1f065f` set current annual cost at INR 5,280,000. Supplier quote `xd45d4a1e193d`, supported by received mail `x644f190f879f`, cost INR 5,808,000 annually, an increase of INR 528,000 (10%). Finance vote `x31a1fa36f089` existed, but VP vote `x89062471f7b3` was a hold, so the price was not cleared. The recommended action was a simulated capacity only request with reminder ledger `x414554e45b39`. The internal analyst's "Done" chat concerned a comparison sheet and was rejected as reservation proof.

The live timeline and duplicate event demonstration are in `docs/DEMO.md`. An unchanged replay gives the same output, and a duplicate revocation event is ignored. At 16:48, delivered mail `x1621e74b446a` becomes the late receipt; the action closes and the reminder is proposed for cancellation. No message or reminder is actually sent.

## Performance

Windows 11, Python 3.12.7, AMD64 Family 23 Model 104. `scripts/benchmark.py` measures both modes on the same machine and questions. The scan baseline uses the same reasoning rules as the indexed entry and scans table rows for lookups. Full timing includes JSONL loading and temporary output. `tracemalloc` reports Python allocation peak, not total process RSS. Changed-question timing applies a revocation and re-answers the opening question. One run per row.

| People | Approach | Total seconds | Peak memory in MiB | Time after one update | Checker points |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1,000 | Baseline scan | 0.5389 | 2.669 | 0.1114 ms | 20/20 |
| 1,000 | Indexed entry | 0.4298 | 2.866 | 0.0654 ms | 20/20 |
| 10,000 | Baseline scan | 16.5905 | 25.754 | 0.2745 ms | 20/20 |
| 10,000 | Indexed entry | 7.3551 | 28.263 | 0.0583 ms | 20/20 |

An upsert refreshes only its ID, room, parent, and attachment buckets as applicable. No stored answer exists to invalidate. The next query re-reads the affected room state. Human review is required before any supplier message, reservation, or spending approval. Separate events with exactly the same timestamp use a deterministic ID tie breaker because the kit supplies no event sequence. The reattached original archive is retained at the workspace root; 30 protected PS 2 files match it byte for byte. The product API and Gemini tests passed with 26/26 tests total, and the frontend production build passed. See `docs/ARCHITECTURE.md`, `docs/SECURITY.md`, `docs/REQUIREMENTS.md`, `docs/BENCHMARKS.md`, and `docs/PRODUCT.md`.
