# CHIEF feature inventory for the video

This inventory maps the implemented local application to the recorded scenes. All business records in the demo are fictional samples. The product interface focuses on the Pune fleet contract within each of two independent official datasets.

| Implemented feature | Where shown | Data and behavior |
| --- | --- | --- |
| Environment and review selectors | Scenes 4, 6, 9 | Fixed authorized questions from the 1,000- and 10,000-employee JSONL datasets |
| Contract search | Scenes 2, 4 | Searches the supported Pune contract in the current sample workspace |
| Reservation status and recommended action | Scenes 2, 4, 6, 9 | Engine follow-up and next-action groups |
| Owner, promise, cutoff and remaining time | Scenes 2, 4, 6 | Task, handoff and agreement terms at the review time |
| Cost comparison, supplier claim and exact increase | Scene 4 | Signed agreement, eligible quotation, mandatory dispatch and supplier mail |
| Finance, VP, policy and supplier-contact controls | Scene 4 | Exact-quote sign-offs, policy and task-linked instruction |
| Reminder proposal and unsent supplier draft | Scene 4 | Deterministic next-action group; clipboard only |
| Evidence table, filters and detail dialog | Scenes 5, 6, 9 | Authorized accepted/rejected records; IDs only in details |
| Six-point decision history and comparison | Scenes 6, 9 | Real question times and engine-computed changes |
| History autoplay | Scene 6 narration | Existing Autoplay control; manual point selection is recorded to keep narration aligned |
| Guided assistant and supported questions | Scenes 7, 9 | `/api/chat` uses the authorized Python decision; unsupported questions disclose scope |
| Optional Gemini explanation and fallback | Scene 7 | Explicit `/api/explain`; sanitized categories only; live/cached/local labels |
| Eight in-memory scenarios and reset | Scene 8 | `/api/simulation` applies events to isolated session engine; no external action |
| Access revocation and duplicate replay | Scenes 8, 10 | Null decision groups after revocation and idempotent duplicate handling |
| Security demonstration | Scene 10 | Five synthetic checks for access, isolation, prompt injection and repeatability |
| Checker, tests and benchmark metrics | Scene 11 | `docs/METRICS.json`; single-run measurements |
| Gemini usage metrics | Scenes 11, 12 | In-process attempted calls, tokens, latency and estimated paid-tier cost |
| Theme preference and system status | Scene 12 | Browser local storage and `/api/ai/status` |

**Architecture:** `Renewal/starter.py` and `Renewal/engine.py` process official JSONL data; `Renewal/product_api.py` serves authorized decisions; `Renewal/product_ai.py` adds optional sanitized prose; `Renewal/frontend/src/App.tsx` renders the actual workspace. The diagram in Scene 3 depicts these files and is not a recreated application screen.

**Limits:** The application is a localhost sample, with simulated viewers, in-memory scenarios and no real messaging, booking or spending integration. Production deployment needs authentication, durable storage and audit logs, tenant membership, monitoring, backups and security testing.
