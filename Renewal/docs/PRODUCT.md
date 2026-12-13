# CHIEF — local product guide

**From scattered information to verified decisions.** CHIEF is a local, read-only demonstration for the fictional PS 2 participant kit. The deterministic Python engine remains the only source of business decisions. The dashboard and optional Gemini layer do not affect official JSONL output.

## Windows setup

Open PowerShell in `Renewal/`:

```powershell
.\setup.ps1
.\start.ps1
```

Open the URL printed by `start.ps1`, normally `http://127.0.0.1:8000`. The script checks ports 8000–8010 and chooses the first available one. Stop with Ctrl+C. If PowerShell blocks local scripts, use `powershell -ExecutionPolicy Bypass -File .\setup.ps1` and the same form for `start.ps1`. The backend serves the built React app, so one local server is enough. No Gemini key is required to start or use it.

For development, run `python -m uvicorn product_api:app --host 127.0.0.1 --port 8000` in one terminal and `npm run dev` from `frontend/` in another. Vite proxies `/api` to the backend.

The official checker workflow has no frontend or API dependencies:

```powershell
python starter.py data/1000/renewal > pilot.jsonl
python check.py renewal 1000 pilot.jsonl
python starter.py data/10000/renewal > rollout.jsonl
python check.py renewal 10000 rollout.jsonl
python -m unittest discover -s tests -v
```

## Gemini setup and limits

Paste your key after `GEMINI_API_KEY=` in the local `Renewal/.env` file. The file is ignored by Git and excluded from the submission ZIP. Restart the server after editing it. `GEMINI_MODEL=` may be left blank; the default is `gemini-3.5-flash-lite`, which appears in Google's [model documentation](https://ai.google.dev/gemini-api/docs/models) and [pricing page](https://ai.google.dev/gemini-api/docs/pricing). If that model is unavailable to your key, set `GEMINI_MODEL` to an available model. This model was not called during development because no key was supplied through this workflow.

The optional integration uses the official [`google-genai` Python SDK](https://ai.google.dev/gemini-api/docs/get-started). It is invoked only by the **Explain with Gemini** button after authorization. It receives four synthetic categories: reservation state, recommended action, price-cleared boolean, and contact-paused boolean. It receives no participant names, IDs, amounts, emails, contracts, raw messages, or user question text. The output is checked for fabricated specifics and never feeds back into engine decisions. Requests use a short timeout and a 160 output token cap. A session call budget, cache, attempted-call counter, and token usage counter are exposed in the Performance panel. The paid-tier estimate uses Google's published text rates for the default model, USD 0.30 per million input tokens and USD 2.50 per million output tokens; actual billing remains unknown until checked with the provider. Missing keys, expired keys, quota errors, and network errors use a deterministic local fallback.

The official checker needs **zero external API calls**. During implementation, no Gemini calls were made and external cost was zero.

## API and data handling

`GET /api/datasets`, `/api/questions`, `/api/timeline`, `/api/benchmarks`, `/api/ai/status`, and `/api/security/demo` support the UI. `POST /api/decision`, `/api/chat`, `/api/explain`, `/api/simulation`, and `/api/simulation/reset` serve selected questions and temporary event replays. There is no raw dataset download endpoint. Decisions accept only a dataset key and an existing question ID. The viewer and timestamp come from that immutable question record; client-supplied fields cannot replace them. Evidence is filtered by the engine's organization, room, viewer, and timestamp checks. A denied viewer receives five null groups and no private detail. Simulations live in server memory behind a session cookie; reset discards them. Official source files are never written.

**Local demo boundary:** choosing another question can switch its fictional simulated viewer. There is no production login or multi-user identity verification. Bind questions to authenticated user identities before deployment outside a local hackathon demo. The server binds to `127.0.0.1` only.

## Verification

`python scripts/verify_archive.py` writes `docs/ARCHIVE-VERIFICATION.json`. It matched 30 protected files against the restored original archive. The ZIP's SHA-256 is `e665bd9da0e585acf294c76a284d235aea1bdf731d54d84f3973491e63b812cf`. No PS 1 folder was extracted.

The official checker passed pilot 20/20 and rollout 20/20 after product implementation. The Python suite passed 26 tests, including API authorization, timeline, all simulation templates, reset, Gemini fallback, cache, quota failure, and sanitization. `npm run build` passed. Browser checks covered overview, timeline, evidence, assistant chat, simulation, duplicate replay, reset, security fixture, and dataset switch. A live Gemini request was intentionally not made.

Create the curated source and output package with `python scripts/package.py`. It excludes `.env`, original participant ZIP, datasets, node modules, caches, PS 1, and temporary files. No external submission is performed.
