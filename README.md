# CHIEF — Enterprise Decision Intelligence

**WorkElate Build & Hired Sprint 2.0 · Problem Statement 2 ("Are the 12 buses booked?")**

CHIEF transforms scattered enterprise records—signed contracts, contract amendments, supplier quotations, email threads, internal chat, policy limits, approval sign-offs, task handoffs, and reminder ledgers—into **deterministic, timestamp-verified, access-controlled decisions** backed by inspectable evidence and safe next-step recommendations.

> [!NOTE]
> **Hackathon Prototype vs. Production System:** CHIEF is a local, read-only hackathon prototype built for the fictional Problem Statement 2 participant environments (`1,000` and `10,000` employee datasets). It uses simulated viewers, in-memory scenario sessions, and read-only action drafts without external messaging, booking, or ERP integrations. See [Current Limitations](#current-limitations) and [Future Improvements](#future-improvements) for production readiness requirements.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Problem Statement 2 & Business Problem](#problem-statement-2--business-problem)
3. [Proposed Solution](#proposed-solution)
4. [Key Features](#key-features)
5. [Application Screenshots](#application-screenshots)
6. [Technical Architecture](#technical-architecture)
7. [Technology Stack](#technology-stack)
8. [Deterministic Decision Engine](#deterministic-decision-engine)
9. [Gemini Integration & Local Fallback](#gemini-integration--local-fallback)
10. [Evidence Validation](#evidence-validation)
11. [Timestamp-Aware Reasoning](#timestamp-aware-reasoning)
12. [Access Control](#access-control)
13. [Scenario Analysis (8 Live What-If Operations)](#scenario-analysis-8-live-what-if-operations)
14. [Duplicate-Event Handling (Idempotency)](#duplicate-event-handling-idempotency)
15. [Support for Both Datasets (1,000 & 10,000 Employees)](#support-for-both-datasets-1000--10000-employees)
16. [Official Correctness Results](#official-correctness-results)
17. [Performance Comparison (Scan vs. Indexed)](#performance-comparison-scan-vs-indexed)
18. [Automated Testing Results](#automated-testing-results)
19. [Installation & Dataset Placement](#installation--dataset-placement)
20. [Environment Variable Setup](#environment-variable-setup)
21. [Running the Application & Checkers](#running-the-application--checkers)
22. [Demonstration Video](#demonstration-video)
23. [Current Limitations](#current-limitations)
24. [Future Improvements](#future-improvements)
25. [Author](#author)

---

## Project Overview

In enterprise operations, finding a message is easy; verifying whether that message is **authorized, effective, unrevoked, and relevant at a specific point in time** is much harder. CHIEF separates factual decision verification from generative prose:

- **Deterministic Python Engine (`Renewal/engine.py`)**: Evaluates every question offline with zero external AI calls, returning five structured decision groups: `agreement`, `price`, `approval`, `followup`, and `next`.
- **FastAPI Backend (`Renewal/product_api.py`)**: Enforces question-scoped authorization, serves evidence payloads, powers a guided deterministic Q&A assistant, runs isolated in-memory what-if simulations, and optionally calls Gemini for sanitized prose.
- **React + TypeScript Workspace (`Renewal/frontend/`)**: Delivers an executive decision dashboard across eight views (`Overview`, `AI Assistant`, `Evidence`, `Decision History`, `Scenario Analysis`, `System Performance`, `Security & Access`, and `Settings`).

---

## Problem Statement 2 & Business Problem

At **4:12 PM IST** on Monday, 14 December 2026, a Pune manufacturing plant needs **12 buses** for its night shift, and the supplier will hold capacity only until **5:00 PM IST** (48 minutes remaining). **Leena Das** (procurement lead) must answer four critical questions before the cutoff:

1. **Are the 12 buses actually reserved?** Someone wrote `"Done"` in internal chat, and **Arjun Mehta** promised to follow up by 3:30 PM—but is there an actual delivered `HOLD <lot> / ...` email to the supplier's booking desk?
2. **What is the real price increase?** The supplier claims an **8%** increase, whereas the authoritative quotation includes mandatory dispatch alongside fleet cost (and excludes optional GPS, taxes, and refundable deposits), resulting in a **10%** recurring increase (**INR 528,000** over the signed current annual baseline of **INR 5,280,000**).
3. **Is that exact quotation approved?** **Neha Iyer** (Finance) cleared the quote, but **Vikram Shah** (VP) placed a hold (`over_limit` is true under room policy), and a VP contact-pause instruction can restrict outreach.
4. **Who owns the follow-up and what should happen next?** Responsibility later transfers via an accepted handoff to **Nisha Paul**, and a qualifying delivery receipt arrives at 4:48 PM—changing the required action from `request_hold` to `closed` while keeping spending approval separate.

Beyond the Pune opening case, the official benchmark tests **121 questions** across 20 renewals in the 1,000-employee pilot and **1,201 questions** across 200 renewals in the 10,000-employee rollout.

---

## Proposed Solution

CHIEF solves this through a strict three-layer separation:

1. **Offline Verified Engine**: Reads JSONL tables (`access`, `chat`, `documents`, `handoffs`, `mail`, `policy`, `reminders`, `signoffs`, `staff`, `tasks`), indexes records by organization, room, ID, parent document, and mail attachment, and resolves every rule deterministically.
2. **Evidence-Linked Product API**: Exposes only viewer-authorized decisions, accepted/rejected evidence items, historical replay across review timestamps, and session-isolated simulations.
3. **Sandboxed Optional AI Layer**: Allows a user to click **Explain with Gemini** to turn four sanitized, abstract state categories into human-readable prose—never exposing names, IDs, amounts, emails, contracts, or raw dataset text, and never letting an LLM decide official answers.

---

## Key Features

- **Five-Group Decision Verification**: Computes `agreement`, `price`, `approval`, `followup`, and `next` with full record citations.
- **Temporal Decision History**: Replays six real review timestamps (`16:12`, `16:24`, `16:36`, `16:43`, `16:48`, `17:01` IST) and diffs what changed between consecutive selections.
- **Accepted vs. Rejected Evidence Inspector**: Surfaces qualifying signed documents, amendments, quotes, emails, policies, sign-offs, handoffs, receipts, and reminders alongside explicit reasons why tempting records (such as `"Done"` chat messages) were rejected.
- **Guided Deterministic AI Assistant + Optional Gemini Prose**: Answers natural-language operational questions directly from the verified engine and tracks live/cached/local-fallback status separately.
- **Eight In-Memory What-If Scenarios**: Simulates quote revisions, withdrawals, Finance approval, VP contact pauses, accepted handoffs, valid deliveries, duplicate replays, and viewer access revocation with instant reset.
- **Zero-Dependency CLI & Checker Compatibility**: `Renewal/starter.py` and `Renewal/engine.py` run on pure Python 3.9+ standard library (`decimal`, `datetime`, `collections`, `re`, `json`) with zero third-party packages.

---

## Application Screenshots

### 1. Overview — Verified Reservation, Cost Comparison & Decision Controls
![CHIEF Overview](docs/screenshots/01_overview.png)

### 2. Evidence — Accepted & Rejected Audit Trail
![CHIEF Evidence](docs/screenshots/02_evidence.png)

### 3. Decision History — Six Real Review Timestamps
![CHIEF Decision History](docs/screenshots/03_decision_history.png)

### 4. AI Assistant — Verified Answers & Optional Gemini Prose
![CHIEF AI Assistant](docs/screenshots/04_ai_assistant.png)

### 5. Scenario Analysis — Isolated In-Memory What-If Engine
![CHIEF Scenario Analysis](docs/screenshots/05_scenario_analysis.png)

### 6. Security & Access — Synthetic Boundary Verification
![CHIEF Security & Access](docs/screenshots/06_security_access.png)

### 7. System Performance — Official Correctness & Scan vs. Indexed Benchmarks
![CHIEF System Performance](docs/screenshots/07_system_performance.png)

---

## Technical Architecture

![CHIEF Technical Architecture](docs/screenshots/08_technical_architecture.png)

### End-to-End System Flow

```mermaid
flowchart LR
    subgraph Data["Official JSONL Inputs (Offline)"]
        J["10 JSONL Tables<br/>(access, chat, documents, handoffs,<br/>mail, policy, reminders, signoffs, staff, tasks)"]
        Q["questions.jsonl<br/>(org, viewer, task, at)"]
    end

    subgraph Core["Deterministic Python Core (Renewal/engine.py)"]
        IDX["In-Memory Indexes<br/>by_id · by_room · by_parent · by_file"]
        AUTH["Access & Timestamp Gate<br/>(org + room + viewer + offset-aware clock)"]
        RULES["Deterministic Rules<br/>Decimal bps · cross-mult limits · handoffs"]
        OUT["5 Verified Result Groups<br/>agreement · price · approval · followup · next"]
    end

    subgraph API["FastAPI Product Layer (Renewal/product_api.py)"]
        EP["REST Endpoints<br/>/api/decision · /api/timeline · /api/chat<br/>/api/simulation · /api/security/demo"]
        AI["Optional Prose Service (product_ai.py)<br/>4 synthetic categories only<br/>Cache + Budget + Local Fallback"]
    end

    subgraph UI["React + TypeScript Workspace (Renewal/frontend/)"]
        VIEWS["8 Views<br/>Overview · AI Assistant · Evidence · History<br/>Scenarios · Performance · Security · Settings"]
    end

    J --> IDX
    Q --> AUTH
    IDX --> AUTH --> RULES --> OUT
    OUT --> EP --> VIEWS
    OUT -. "4 sanitized categories only<br/>(never raw records or IDs)" .-> AI
    AI -. "Prose or local fallback" .-> EP
```

- **Core Decision Layer**: [Renewal/starter.py](Renewal/starter.py) · [Renewal/engine.py](Renewal/engine.py)
- **Product API Layer**: [Renewal/product_api.py](Renewal/product_api.py)
- **Optional AI Prose Layer**: [Renewal/product_ai.py](Renewal/product_ai.py)
- **Frontend Workspace**: [Renewal/frontend/src/App.tsx](Renewal/frontend/src/App.tsx) · [Renewal/frontend/src/style.css](Renewal/frontend/src/style.css)
- **Additional Docs**: [Renewal/docs/ARCHITECTURE.md](Renewal/docs/ARCHITECTURE.md) · [Renewal/docs/PRODUCT.md](Renewal/docs/PRODUCT.md) · [Renewal/docs/SECURITY.md](Renewal/docs/SECURITY.md) · [Renewal/docs/BENCHMARKS.md](Renewal/docs/BENCHMARKS.md)

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| **Decision Engine** | Python 3.9+ Standard Library (`datetime`, `decimal`, `collections`, `re`, `json`) |
| **Backend API** | FastAPI, Uvicorn, Pydantic |
| **Optional AI Prose** | `google-genai` SDK (default model `gemini-3.5-flash-lite`, local fallback built in) |
| **Frontend UI** | React 19, TypeScript, Vite, Lucide Icons |
| **Testing & QA** | Python `unittest`, FastAPI `TestClient`, official `check.py` |
| **Demo Media Pipeline** | Playwright, FFmpeg / FFprobe, ElevenLabs narration sync (`demo_video/replace_narration.py`) |

---

## Deterministic Decision Engine

`Engine` (`Renewal/engine.py`) enforces strict rule ordering across all five groups:

```mermaid
flowchart TD
    S["Question (org, viewer, task, at)"] --> T{"Task exists &<br/>eligible(task, clock)?"}
    T -- No --> NULL["Return all 5 groups = null"]
    T -- Yes --> A{"Latest access grant<br/>for viewer in room?"}
    A -- "No / Revoked" --> NULL
    A -- Yes --> AGR["1. Agreement<br/>Signed source + latest signed<br/>effective amendments per series"]
    AGR --> PRC["2. Price<br/>Highest revision issued quote<br/>attached to supplier received mail;<br/>Decimal ROUND_HALF_UP bps"]
    PRC --> APP["3. Approval<br/>Latest room policy limits,<br/>exact-quote Finance & VP sign-offs,<br/>task-linked VP pause chat"]
    APP --> FOL["4. Follow-up<br/>Owner via accepted handoffs;<br/>earliest qualifying HOLD receipt<br/>before cutoff"]
    FOL --> NXT{"5. Next Action Priority"}
    NXT -- "Receipt exists" --> C1["closed / cancel live reminder"]
    NXT -- "clock >= cutoff" --> C2["escalate / cancel live reminder"]
    NXT -- "VP paused contact" --> C3["pause_contact / due - 15m reminder"]
    NXT -- "Finance & VP cleared" --> C4["review_price / due - 15m reminder"]
    NXT -- "Otherwise" --> C5["request_hold / due - 15m reminder"]
```

1. **`agreement`**: Validates the signed agreement from `tasks.source`, extracts schedule `lot`, authorized `supplier` address, booking `desk`, and `cutoff`, applies the latest effective signed amendment per `series`, computes `original` (Fleet) and `current` (`Fleet + Standby vehicles - Service credit`) annual INR.
2. **`price`**: Filters quotations for `kind == 'quotation'`, `status == 'issued'`, matching `parent` and `lot`, `eligible(..., effective=True)`, before exclusive `access_ends`, and attached to a `received` email from the authorized `supplier`. Selects highest `(revision, at, id)`, sums annual `Fleet + Dispatch`, adds one-time `Mobilisation` for `year_one`, excludes optional GPS/taxes/deposits, and computes `bps` via `Decimal` `ROUND_HALF_UP`.
3. **`approval`**: Resolves the latest room `policy`, checks `over_limit` with exact cross-multiplication (`10000 * increase > policy['max_bps'] * current or year_one > policy['year_one_limit']`), validates exact-quote sign-offs from `finance` (`cleared`) and `vp` (`exception` when `over_limit`, else `approved`/`exception`), and checks the latest task-linked VP chat for `"Pause supplier contact"`.
4. **`followup`**: Resolves `owner_at` using latest accepted handoffs at question time and at each candidate email delivery time; qualifies a delivery receipt only when `delivery == 'delivered'`, `to == desk`, `body.startswith('HOLD ' + lot + ' / ')`, `task['at'] <= delivered < cutoff`, and sender is the then-owner or org lead; assigns `kept`/`late`/`open`/`overdue`/`expired`.
5. **`next`**: Applies priority order `closed` → `escalate` → `pause_contact` → `review_price` → `request_hold`, and manages single-reminder proposals (`create`, `keep`, `replace`, `cancel`, `none`) at `due - 15 minutes`.

---

## Gemini Integration & Local Fallback

Implemented in `Renewal/product_ai.py` (`ProseService`):

- **Explicit Invocation Only**: Triggered solely by `POST /api/explain` (**Explain with Gemini**). Never invoked during `starter.py` CLI runs or official `check.py` evaluation.
- **Strict Sanitization**: Sends only four coarse categories (`state`, `action`, `cleared` boolean, `paused` boolean). Zero names, record IDs, INR figures, emails, contract text, or raw user questions leave the server.
- **Output Guardrail**: Rejects empty responses, responses >700 chars, or responses containing digits, currency/email symbols (`@`, `$`, `₹`), or hex IDs (`x[0-9a-f]{8}`), falling back automatically to deterministic local prose.
- **Resilience & Cost Controls**: Server-side `.env` key (never exposed to browser), 15-second timeout, 160 output token limit, in-memory response cache (`gemini_cached`), configurable `GEMINI_MAX_CALLS` session budget, and automatic `local_fallback` on missing keys, invalid keys, quota errors, or outages.

---

## Evidence Validation

The Evidence engine (`evidence()` in `Renewal/product_api.py`) cross-checks every referenced record against `org`, `room`, and `eligible(row, clock)` before returning it to the UI. Both accepted records (agreement, riders, quote, supplier mail, policy, sign-offs, VP instruction, handoff, delivery receipt, reminder ledger) and rejected examples (e.g., an internal room chat saying `"Done"` that is not a delivered `HOLD` email to the agreement desk) are surfaced with explicit acceptance/rejection reasons.

---

## Timestamp-Aware Reasoning

Every timestamp is parsed via `when()` (`datetime.fromisoformat` with required timezone offset, normalized to UTC and formatted in `+05:30` IST). Availability checks enforce:

- **Inclusive start**: `at <= clock` and (when applicable) `effective <= clock`
- **Exclusive end / revocation / cutoff**: `clock < access_ends` and `delivered < cutoff`
- **No future leakage**: Later deliveries, handoffs, or approvals are invisible at earlier review timestamps (e.g., `16:12` never sees the `16:48` delivery).
- **Deterministic tie-breaking**: When separate IDs share an identical timestamp, `(when(at), id)` provides a stable total order.

---

## Access Control

- `Engine.answer()` verifies `task` existence/eligibility in `question['org']` and checks the latest `access` entry for `(org, room, viewer)` at `clock`.
- If missing or `state != 'grant'`, all five groups return `null` (`denied`) and zero contract/evidence details are emitted.
- In `product_api.py`, `/api/decision`, `/api/chat`, `/api/explain`, and `/api/simulation` accept only `(dataset, question_id)` from the server's immutable question bundle—client-supplied `viewer` or `at` fields are ignored (verified by `test_browser_cannot_claim_viewer`).
- `/api/security/demo` runs five synthetic in-memory checks (authorized baseline, unknown viewer nulling, cross-org nulling, prompt-injection resistance, and repeat idempotence).

---

## Scenario Analysis (8 Live What-If Operations)

Backed by `POST /api/simulation` and `POST /api/simulation/reset` using session-isolated in-memory engine copies (`chief_session` HTTP-only cookie):

1. `new_quote_revision` — Supplier issues a higher revision quotation with attached mail.
2. `withdraw_quote` — Supplier sets `access_ends` on the current quotation.
3. `finance_approval` — Finance casts a `cleared` sign-off on the exact quote.
4. `vp_pause` — VP posts `"Pause supplier contact for this task."` in task-linked chat.
5. `accepted_handoff` — Responsibility transfers via an `accepted` handoff to backup staff.
6. `valid_delivery` — Qualifying `HOLD <lot> / ...` mail arrives at the agreement desk before cutoff.
7. `duplicate_replay` — Re-applies an identical `access` event and confirms `applied: false` (no state change).
8. `access_revocation` — Revokes the viewer's room grant, immediately returning five `null` decision groups and stripping `before` evidence from the response.

---

## Duplicate-Event Handling (Idempotency)

`Engine.apply_event(table, record)` upserts by `(org, id)`:
- If an existing record equals the incoming record (`old == record`), `apply_event` returns `False` and performs zero mutations.
- If a record is new or modified, only the affected lookup buckets (`by_id`, `by_room`, `by_parent`, `by_file`) are updated.
- Reminder proposals remain idempotent (`keep` when owner and reminder time match).

---

## Support for Both Datasets (1,000 & 10,000 Employees)

Both independent environments share the exact same `Engine`, `product_api.py`, and React UI without dataset-specific hardcoding:

- **Pilot (`1,000` employees)**: `Renewal/data/1000/renewal` — 20 renewals, 121 questions, opening question `x29e267e6f08b`.
- **Rollout (`10,000` employees)**: `Renewal/data/10000/renewal` — 200 renewals, 1,201 questions, opening question `x3f117b2f2c07`.

---

## Official Correctness Results

Verified directly with the official challenge checker (`Renewal/check.py`):

| Dataset | Questions | Decision Groups | Official Score | Status |
| --- | ---: | ---: | ---: | --- |
| **Pilot (1,000 employees)** | 121 / 121 (0 missing) | 605 / 605 | **20.00 / 20** | PASS |
| **Rollout (10,000 employees)** | 1,201 / 1,201 (0 missing) | 6,005 / 6,005 | **20.00 / 20** | PASS |
| **Combined Total** | **1,322 / 1,322** | **6,610 / 6,610** | **40.00 / 40** | **PASS** |

- External AI calls during official evaluation: **0**
- External cost during official evaluation: **USD 0.00**
- Protected original challenge files verified against the official archive (`scripts/verify_archive.py`): **30 / 30 SHA-256 matches**

---

## Performance Comparison

Recorded in [Renewal/docs/METRICS.json](Renewal/docs/METRICS.json) via `Renewal/scripts/benchmark.py` (Windows 11, Python 3.12.7, AMD64 Family 23 Model 104, single run per row; `tracemalloc` measures Python allocations, not total process RSS):

| Dataset Size | Approach | Total Execution Time | Peak Python Memory (`tracemalloc`) | Single-Update Re-Answer Time | Checker Score |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1,000 employees | Baseline scan (`indexed=False`) | 0.5389 s | 2.669 MiB | 0.1114 ms | 20/20 |
| 1,000 employees | Indexed lookup (`indexed=True`) | **0.4298 s** (~1.25x faster) | 2.866 MiB | **0.0654 ms** | 20/20 |
| 10,000 employees | Baseline scan (`indexed=False`) | 16.5905 s | 25.754 MiB | 0.2745 ms | 20/20 |
| 10,000 employees | Indexed lookup (`indexed=True`) | **7.3551 s** (~2.26x faster) | 28.263 MiB | **0.0583 ms** | 20/20 |

*Trade-off:* Indexed lookup uses ~9–10% more Python allocation memory to maintain `(org, room)`, `(org, id)`, `parent`, and `files` lookup tables in exchange for ~2.26x faster full execution and ~4.7x faster single-event update re-answering at 10,000 employees.

---

## Automated Testing Results

Executed via `python -m unittest discover -s tests -v` inside `Renewal/`:

- **26 / 26 tests passed** (`test_engine.py`: 14 tests; `test_product.py`: 12 tests, 0 failures, 0 skipped)
- Covers temporal boundaries, cutoff exclusivity, quote withdrawal, signed amendments, money/basis-points rounding, policy updates, indexed-vs-scan parity across all 121 pilot questions, API viewer tampering resistance, timeline progression, deterministic chat, all 8 simulation templates, reset, security demo checks, and Gemini missing-key / cache / budget / quota-failure / hallucination-rejection fallbacks.
- **Frontend Production Build** (`npm run build` in `Renewal/frontend/`): **Passed** (`tsc -b && vite build`).

---

## Installation & Dataset Placement

### 1. Place Organizer Datasets Locally

> [!IMPORTANT]
> Official WorkElate organizer datasets, challenge PDFs, and `check.py` are **excluded from this public repository** via `.gitignore`. Authorized participants must copy the official `Renewal` kit files locally before running the web app or checkers:

```text
Renewal/
├── check.py                  # Official WorkElate checker (local only)
└── data/
    ├── 1000/renewal/*.jsonl  # 1,000-employee pilot dataset (local only)
    └── 10000/renewal/*.jsonl # 10,000-employee rollout dataset (local only)
```

### 2. Install Dependencies & Build Frontend

From `Renewal/` (Windows PowerShell):

```powershell
.\setup.ps1
```

Or manually:

```powershell
cd Renewal
python -m pip install -r requirements.txt
cd frontend
npm ci
npm run build
```

---

## Environment Variable Setup

Copy `Renewal/.env.example` to `Renewal/.env` and configure as needed (no key is required for the core app or offline checkers):

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_ENABLED=false
GEMINI_MAX_CALLS=20
```

Never commit `Renewal/.env` or expose `GEMINI_API_KEY` in client code.

---

## Running the Application & Checkers

### Start the Full-Stack Dashboard

```powershell
cd Renewal
.\start.ps1
```

Open the printed local URL (typically `http://127.0.0.1:8000`).

### Run the Offline Decision Engine & Official Checkers

```powershell
cd Renewal
python starter.py data/1000/renewal --inspect
python starter.py data/1000/renewal > pilot.jsonl
python check.py renewal 1000 pilot.jsonl

python starter.py data/10000/renewal > rollout.jsonl
python check.py renewal 10000 rollout.jsonl
```

### Run Automated Tests

```powershell
cd Renewal
python -m unittest discover -s tests -v
```

### Reproduce Benchmarks

```powershell
cd Renewal
python scripts/benchmark.py --size both
```

---

## Demonstration Video

- **Narration & Sync Workflow**: `demo_video/elevenlabs_narration/` contains the 13 extracted chapter scripts, `demo_video/ELEVENLABS_AUDIO_GUIDE.md` documents voice generation settings and expected MP3 filenames, and `demo_video/replace_narration.py` synchronizes the professional ElevenLabs voiceover with the real browser recordings, normalizes audio loudness (`-16 LUFS`), regenerates synchronized `.srt` captions, and renders a 1920x1080 H.264 MP4 (`demo_video/CHIEF_Final_Product_Demo.mp4`).
- **GitHub Hosting Recommendation**: Large `.mp4` binaries are excluded from standard Git history via `.gitignore`. Publish the final rendered MP4 as a **GitHub Release asset** (or unlisted YouTube/Loom/Drive link for judges) and link it from the release notes.

---

## Current Limitations

- **Localhost Prototype**: Binds strictly to `127.0.0.1` with no production authentication, SSO, or multi-tenant user database; switching questions in the UI switches the question's simulated viewer.
- **In-Memory Session State**: Scenario simulations and Gemini session usage counters are stored in Python process memory and reset on server restart.
- **Read-Only Drafts & Proposals**: Generates supplier hold drafts and reminder ledger proposals locally; does not send emails, reserve buses, approve expenditure, or schedule reminders externally.
- **Tie-Breaking Assumption**: When distinct record IDs share the exact same timestamp, the engine breaks ties lexicographically by record ID.

---

## Future Improvements

- Real enterprise authentication (OIDC/SAML SSO) and server-enforced RBAC/tenant isolation.
- Durable PostgreSQL/event-store persistence and immutable audit logging for decisions, overrides, and AI explanations.
- Live connector ingestion (Gmail/Outlook, Slack/Teams, ERP/procurement systems) with signed webhook verification and idempotent event queues.
- Continuous CI/CD pipeline, OpenTelemetry monitoring, automated secret scanning, and independent penetration testing.

---

## Author

**Mannan Shariff**
- GitHub: [https://github.com/MannanShariff](https://github.com/MannanShariff)
- LinkedIn: [https://www.linkedin.com/in/mannan-shariff/](https://www.linkedin.com/in/mannan-shariff/)
