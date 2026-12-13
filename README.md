# CHIEF — Enterprise Decision Intelligence

**Turn fragmented enterprise records into verified, audit-ready decisions.**

CHIEF transforms scattered contracts, amendments, supplier quotes, emails, chat logs, policies, sign-offs, and handoffs into **deterministic, timestamp-aware, access-controlled decisions**—paired with a React workspace and an optional, privacy-sanitized Gemini prose layer.

---

## Product Demo Video

[![Watch CHIEF Product Walkthrough (7m 56s)](demo_video/CHIEF_Thumbnail.png)](https://drive.google.com/file/d/1yYz3TjcMQjKef5nHxyaWD95SWBhoBLeB/view?usp=sharing)

**[▶ Watch the Product Walkthrough on Google Drive (7m 56s · 1080p)](https://drive.google.com/file/d/1yYz3TjcMQjKef5nHxyaWD95SWBhoBLeB/view?usp=sharing)**

---

## The Problem & Solution

In high-stakes procurement escalations, finding a message is easy—verifying whether it is **valid, delivered to the right desk, within policy, and current at a given timestamp** is hard:

- **Proof over chat claims:** Rejects informal `"Done"` chat messages and verifies actual `HOLD` email deliveries before the cutoff.
- **Exact financial comparison:** Catches hidden recurring line items (e.g., mandatory dispatch turning a claimed `8%` supplier hike into `10%` / `INR 528,000`) using exact `Decimal` arithmetic.
- **Split approvals & contact rules:** Separates capacity holds from Finance/VP spending sign-offs and enforces VP contact-pause instructions.
- **Temporal & access isolation:** Enforces room/viewer grants and prevents future records from leaking into earlier review timestamps.

---

## Architecture & Decision Flow

![CHIEF Technical Architecture](docs/screenshots/08_technical_architecture.png)

```mermaid
flowchart LR
    Data["10 JSONL Tables<br/>(contracts · mail · chat · policy · signoffs · handoffs)"] --> Index["In-Memory Indexes<br/>by_id · by_room · by_parent · by_file"]
    Query["Point-in-Time Query<br/>(org · viewer · task · clock)"] --> Gate["Access & Timestamp Gate"]
    Index --> Gate --> Engine["Deterministic Rules Engine<br/>(Renewal/engine.py)"]
    Engine --> Groups["5 Verified Groups<br/>agreement · price · approval · followup · next"]
    Groups --> API["FastAPI Service<br/>(Renewal/product_api.py)"] --> UI["React + TypeScript UI<br/>(8 Interactive Views)"]
    Groups -. "4 coarse categories only<br/>(zero PII, IDs, or amounts)" .-> AI["Optional Gemini Prose<br/>(Cache + Local Fallback)"]
    AI -.-> API
```

### Decision Engine Pipeline

```mermaid
flowchart TD
    Q["Query (org, viewer, task, at)"] --> A{"Task eligible &<br/>viewer access granted?"}
    A -- No --> N["Return 5 null groups"]
    A -- Yes --> B["1. Agreement: signed source + latest effective riders"]
    B --> C["2. Price: highest issued quote with supplier mail + Decimal bps"]
    C --> D["3. Approval: policy limits + Finance/VP sign-offs + VP pause"]
    D --> E["4. Follow-up: accepted handoffs + HOLD receipt before cutoff"]
    E --> F{"5. Next Action"}
    F -- "Valid receipt" --> F1["closed"]
    F -- "Past cutoff" --> F2["escalate"]
    F -- "VP paused" --> F3["pause_contact"]
    F -- "Both cleared" --> F4["review_price"]
    F -- "Open pending" --> F5["request_hold"]
```

---

## Key Screens

| Overview & Controls | Evidence Audit Trail |
| :---: | :---: |
| ![Overview](docs/screenshots/01_overview.png) | ![Evidence](docs/screenshots/02_evidence.png) |

| Decision History (Time Replay) | AI Assistant & Gemini Prose |
| :---: | :---: |
| ![Decision History](docs/screenshots/03_decision_history.png) | ![AI Assistant](docs/screenshots/04_ai_assistant.png) |

| Scenario Analysis (What-If Engine) | Security & System Performance |
| :---: | :---: |
| ![Scenario Analysis](docs/screenshots/05_scenario_analysis.png) | ![System Performance](docs/screenshots/07_system_performance.png) |

---

## Verified Accuracy & Performance

| Dataset Scale | Questions / Groups | Correctness | Scan Baseline | Indexed Engine | Single-Update Re-Answer |
| ---: | ---: | :---: | ---: | ---: | ---: |
| **1,000 employees** | 121 / 605 | **100% (20/20)** | 0.5389 s | **0.4298 s** (~1.25x faster) | **0.0654 ms** |
| **10,000 employees** | 1,201 / 6,005 | **100% (20/20)** | 16.5905 s | **7.3551 s** (~2.26x faster) | **0.0583 ms** |

- **Automated Tests:** `26 / 26` passing (`Renewal/tests/test_engine.py` & `Renewal/tests/test_product.py`).
- **Offline Determinism:** `0` external AI calls required for core decision verification.

---

## Quick Start

```powershell
# 1. Install dependencies & build frontend
cd Renewal
.\setup.ps1

# 2. (Optional) Copy .env.example to .env if enabling Gemini prose explanations
copy .env.example .env

# 3. Start the application (serves API + React UI on http://127.0.0.1:8000)
.\start.ps1
```

### Run Tests & Benchmarks

```powershell
cd Renewal
python -m unittest discover -s tests -v
python scripts/benchmark.py --size both
```

---

## Tech Stack

`Python 3.9+` · `FastAPI` · `React 19` · `TypeScript` · `Vite` · `google-genai` (optional with local fallback) · `FFmpeg`

---

## Author

**Mannan Shariff** — [GitHub](https://github.com/MannanShariff) · [LinkedIn](https://www.linkedin.com/in/mannan-shariff/)
