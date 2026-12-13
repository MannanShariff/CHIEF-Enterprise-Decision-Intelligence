# CHIEF — Enterprise Decision Intelligence

**From fragmented enterprise records to verified, audit-ready operational decisions.**

CHIEF unifies scattered contracts, amendments, supplier quotations, email threads, internal chat logs, policy limits, approval sign-offs, ownership handoffs, and reminder ledgers into a **deterministic, timestamp-aware, access-controlled decision engine** paired with an interactive React workspace and an optional, sanitized Gemini prose layer.

---

## Product Walkthrough Video

[![Watch CHIEF — Full Product Walkthrough (7m 56s, 1080p)](demo_video/CHIEF_Thumbnail.png)](https://github.com/MannanShariff/CHIEF-Enterprise-Decision-Intelligence/raw/main/demo_video/CHIEF_Final_Product_Demo.mp4)

**[▶ Play Full Product Walkthrough (7m 56s · 1080p Full HD · 24.0 MiB)](https://github.com/MannanShariff/CHIEF-Enterprise-Decision-Intelligence/raw/main/demo_video/CHIEF_Final_Product_Demo.mp4)** · [Download Subtitles (.srt)](demo_video/CHIEF_Final_Subtitles.srt)

<details>
<summary><strong>Video Chapter Index (7m 56s · 1.75x Pacing)</strong></summary>

| Timestamp | Chapter | Duration |
| :---: | --- | :---: |
| `00:00` | 1. CHIEF \| Clarity in every decision | 24.6s |
| `00:25` | 2. The 5:00 PM procurement decision problem | 36.0s |
| `01:01` | 3. System architecture & deterministic verification | 35.5s |
| `01:36` | 4. Overview — Cost variance, controls & next action | 42.1s |
| `02:18` | 5. Evidence — Accepted & rejected audit trail | 37.4s |
| `02:56` | 6. Decision History — Six point-in-time reviews | 39.2s |
| `03:35` | 7. AI Assistant — Verified Q&A & optional Gemini prose | 40.5s |
| `04:15` | 8. Scenario Analysis — Eight live what-if simulations | 39.1s |
| `04:54` | 9. Scale validation — 10,000-employee environment | 39.5s |
| `05:34` | 10. Security boundaries & access isolation | 38.8s |
| `06:13` | 11. Accuracy & scan-vs-indexed performance | 42.8s |
| `06:55` | 12. Preferences & runtime integration status | 32.7s |
| `07:28` | 13. Verified decisions. Explainable evidence. | 28.2s |

</details>

---

## Why CHIEF Exists

Enterprise operations break down when critical decisions depend on unstructured messages scattered across channels. Finding a message is easy—verifying whether it is **legally effective, delivered to the right desk, within policy, unrevoked, and valid for a given viewer at an exact timestamp** is hard.

Consider a real-world fleet procurement escalation at **4:12 PM IST** with a **5:00 PM supplier capacity cutoff**:
- **Capacity vs. Chat:** An internal chat message reading `"Done"` cannot prove a valid `HOLD` booking was delivered to the supplier's capacity desk.
- **Hidden Pricing Variance:** A supplier claims an `8%` price increase, while the authoritative quotation includes mandatory dispatch alongside fleet cost—creating an actual **`10%` (`INR 528,000`)** recurring increase over the signed `INR 5,280,000` baseline.
- **Split Approvals & Contact Rules:** Finance has cleared the quote, but VP approval is pending because policy limits are exceeded, and VP instructions in chat can pause supplier outreach independently of reservation status.
- **Dynamic Ownership & Cutoffs:** Ownership transfers via accepted handoffs, and capacity reservations must be separated from spending approvals before the cutoff expires.

CHIEF resolves all five decision dimensions—**`agreement`**, **`price`**, **`approval`**, **`followup`**, and **`next`**—deterministically from raw records, with every answer linked to inspectable source evidence.

---

## System Architecture

![CHIEF Technical Architecture](docs/screenshots/08_technical_architecture.png)

### End-to-End Data & Verification Flow

```mermaid
flowchart LR
    subgraph Sources["Structured Operational Records"]
        J["10 Event & Master Tables<br/>(access · chat · documents · handoffs · mail<br/>policy · reminders · signoffs · staff · tasks)"]
        Q["Point-in-Time Query<br/>(org · viewer · task · timestamp)"]
    end

    subgraph Engine["Deterministic Decision Engine (Renewal/engine.py)"]
        IDX["In-Memory Indexes<br/>by_id · by_room · by_parent · by_file"]
        AUTH["Access & Temporal Gate<br/>(org + room + viewer + offset-aware clock)"]
        RULES["Rule & Arithmetic Evaluator<br/>Decimal bps · policy cross-mult · handoffs"]
        OUT["5 Verified Decision Groups<br/>agreement · price · approval · followup · next"]
    end

    subgraph API["FastAPI Service Layer (Renewal/product_api.py)"]
        EP["Authorized REST Endpoints<br/>/api/decision · /api/timeline · /api/chat<br/>/api/simulation · /api/security/demo"]
        AI["Optional Prose Service (product_ai.py)<br/>4 coarse categories only<br/>Cache · Budget · Local Fallback"]
    end

    subgraph UI["React + TypeScript Workspace (Renewal/frontend/)"]
        VIEWS["8 Operational Views<br/>Overview · AI Assistant · Evidence · History<br/>Scenarios · Performance · Security · Settings"]
    end

    J --> IDX
    Q --> AUTH
    IDX --> AUTH --> RULES --> OUT
    OUT --> EP --> VIEWS
    OUT -. "4 abstract categories only<br/>(zero PII, IDs, or amounts)" .-> AI
    AI -. "Prose or deterministic fallback" .-> EP
```

---

## Deterministic Decision Engine Flowchart

```mermaid
flowchart TD
    S["Incoming Query (org, viewer, task, at)"] --> T{"Task exists &<br/>eligible(task, clock)?"}
    T -- No --> NULL["Deny: return 5 null groups"]
    T -- Yes --> A{"Latest access entry<br/>for viewer in room == grant?"}
    A -- "No / Revoked" --> NULL
    A -- Yes --> AGR["1. Agreement<br/>Validate signed contract + latest<br/>effective signed riders per series"]
    AGR --> PRC["2. Price<br/>Select highest issued quote with<br/>authorized supplier mail;<br/>compute Decimal ROUND_HALF_UP bps"]
    PRC --> APP["3. Approval<br/>Check room policy limits,<br/>exact-quote Finance & VP sign-offs,<br/>and task-linked VP pause chat"]
    APP --> FOL["4. Follow-up<br/>Resolve owner via accepted handoffs;<br/>verify earliest HOLD receipt before cutoff"]
    FOL --> NXT{"5. Next Action Priority"}
    NXT -- "Valid receipt exists" --> C1["closed · cancel live reminder"]
    NXT -- "clock >= cutoff" --> C2["escalate · cancel live reminder"]
    NXT -- "VP paused contact" --> C3["pause_contact · due - 15m reminder"]
    NXT -- "Finance & VP cleared" --> C4["review_price · due - 15m reminder"]
    NXT -- "Open & pending" --> C5["request_hold · due - 15m reminder"]
```

---

## Product Walkthrough

### 1. Overview — Verified Decision, Cost Variance & Controls
Surfaces reservation status, recommended next action, cutoff countdown, ownership, recurring vs. year-one cost breakdown, policy limits, approval votes, and a copy-only supplier hold draft.

![CHIEF Overview](docs/screenshots/01_overview.png)

### 2. Evidence — Accepted & Rejected Audit Trail
Lists every authorized record supporting the active decision alongside explicitly rejected alternatives (such as unaddressed chat messages), with full source excerpts on demand.

![CHIEF Evidence](docs/screenshots/02_evidence.png)

### 3. Decision History — Point-in-Time Replay
Replays the lifecycle of a case across real review timestamps (`16:12` → `17:01` IST), computing diffs between consecutive states without leaking future records into earlier reviews.

![CHIEF Decision History](docs/screenshots/03_decision_history.png)

### 4. AI Assistant — Engine-Grounded Q&A & Optional Gemini Prose
Answers operational questions directly from verified engine outputs with clickable evidence citations. The optional **Explain with Gemini** button generates short prose from four sanitized categories and falls back locally if unavailable.

![CHIEF AI Assistant](docs/screenshots/04_ai_assistant.png)

### 5. Scenario Analysis — Isolated What-If Simulations
Applies live operational events (quote revisions, withdrawals, Finance approvals, VP pauses, handoffs, booking deliveries, duplicate replays, and access revocations) in session-isolated memory with instant reset.

![CHIEF Scenario Analysis](docs/screenshots/05_scenario_analysis.png)

### 6. Security & Access — Boundary Verification
Validates tenant/room isolation, unknown-viewer nulling, prompt-injection immunity, and deterministic repeatability on demand.

![CHIEF Security & Access](docs/screenshots/06_security_access.png)

### 7. System Performance — Accuracy & Scan vs. Indexed Benchmarks
Tracks execution latency, peak Python allocation memory, incremental update times, and verified accuracy across both 1,000- and 10,000-employee datasets.

![CHIEF System Performance](docs/screenshots/07_system_performance.png)

---

## Core Engineering Capabilities

| Capability | Implementation Details |
| --- | --- |
| **Zero-Dependency Core** | [engine.py](Renewal/engine.py) & [starter.py](Renewal/starter.py) run purely on the Python 3.9+ standard library (`decimal`, `datetime`, `collections`, `re`, `json`). |
| **Temporal Correctness** | Enforces offset-aware UTC normalization, inclusive `at`/`effective` start bounds, exclusive `access_ends`/`cutoff` bounds, and deterministic `(when(at), id)` tie-breaking. |
| **Exact Financial Math** | Parses monthly/annual/one-time line items into whole INR and computes basis points using `Decimal` `ROUND_HALF_UP` and cross-multiplication limit checks. |
| **Access Isolation** | Verifies `(org, room, viewer)` grants before returning any decision or evidence; API endpoints bind strictly to immutable question IDs and ignore client-spoofed viewers/timestamps. |
| **Idempotent Upserts** | `Engine.apply_event(table, record)` deduplicates identical replays (`returns False`) and incrementally refreshes only touched `(org, id)`, `(org, room)`, `parent`, and `files` index buckets. |
| **Sanitized AI Layer** | [product_ai.py](Renewal/product_ai.py) sends only `{state, action, cleared, paused}` to Gemini, screens responses for hallucinated numbers/IDs/emails, caches replies, caps session calls, and guarantees deterministic local fallback. |

---

## Accuracy & Scale Benchmarks

Measured across **1,322 questions** (**6,610 decision groups**) spanning two independent enterprise environments (`1,000` and `10,000` employees) with **0 external AI calls**:

| Environment Size | Questions / Groups | Correctness | Approach | Total Execution | Peak Python Memory (`tracemalloc`) | Single-Event Re-Answer |
| ---: | ---: | :---: | --- | ---: | ---: | ---: |
| **1,000 employees** | 121 / 605 | **100% (20/20)** | Scan baseline | 0.5389 s | 2.669 MiB | 0.1114 ms |
| **1,000 employees** | 121 / 605 | **100% (20/20)** | **Indexed** | **0.4298 s** (~1.25x faster) | 2.866 MiB | **0.0654 ms** |
| **10,000 employees** | 1,201 / 6,005 | **100% (20/20)** | Scan baseline | 16.5905 s | 25.754 MiB | 0.2745 ms |
| **10,000 employees** | 1,201 / 6,005 | **100% (20/20)** | **Indexed** | **7.3551 s** (~2.26x faster) | 28.263 MiB | **0.0583 ms** |

- **Automated Test Suite:** `26 / 26` unit & API integration tests passing (`0.967s`, covering temporal logic, arithmetic, access revocation, all 8 simulation templates, API tampering protection, and Gemini cache/budget/fallback behavior).

---

## Technology Stack

- **Decision Engine:** Python 3.9+ Standard Library
- **Backend API:** FastAPI, Uvicorn, Pydantic
- **AI Prose Layer:** `google-genai` SDK (`gemini-3.5-flash-lite`, optional with local fallback)
- **Frontend UI:** React 19, TypeScript, Vite, Lucide Icons
- **Media & Sync Pipeline:** Playwright, FFmpeg / FFprobe, ElevenLabs narration sync ([replace_narration.py](demo_video/replace_narration.py))

---

## Quick Start

### 1. Prerequisites & Dataset Directory

Place your environment JSONL datasets under `Renewal/data/` (`1000/renewal/` and `10000/renewal/`). Raw datasets and `.env` secrets are excluded from version control via [.gitignore](.gitignore).

### 2. Install & Build

```powershell
cd Renewal
.\setup.ps1
```

Or install manually:

```powershell
cd Renewal
python -m pip install -r requirements.txt
cd frontend
npm ci
npm run build
```

### 3. Configure Environment (Optional Gemini Prose)

Copy [Renewal/.env.example](Renewal/.env.example) to `Renewal/.env`. The entire decision engine and workspace run fully offline without an API key.

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_ENABLED=false
GEMINI_MAX_CALLS=20
```

### 4. Run the Application

```powershell
cd Renewal
.\start.ps1
```

Open the printed local URL (default `http://127.0.0.1:8000`).

### 5. Run Tests, CLI Engine & Benchmarks

```powershell
cd Renewal

# Automated unit & FastAPI integration suite (26 tests)
python -m unittest discover -s tests -v

# Standalone offline decision engine CLI
python starter.py data/1000/renewal > pilot.jsonl
python starter.py data/10000/renewal > rollout.jsonl

# Scan vs. indexed performance benchmark
python scripts/benchmark.py --size both
```

---

## Architecture Roadmap

- Enterprise SSO (OIDC/SAML) and server-enforced multi-tenant RBAC.
- Durable PostgreSQL event storage with immutable audit trails for approvals and overrides.
- Real-time webhook ingestion for email (Gmail/Outlook), messaging (Slack/Teams), and ERP procurement systems.
- OpenTelemetry observability, CI/CD pipelines, and automated security scanning.

---

## Author

**Mannan Shariff**
- GitHub: [https://github.com/MannanShariff](https://github.com/MannanShariff)
- LinkedIn: [https://www.linkedin.com/in/mannan-shariff/](https://www.linkedin.com/in/mannan-shariff/)
