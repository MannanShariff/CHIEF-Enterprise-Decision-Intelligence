# CHIEF: screen by screen

This guide describes the local sample workspace as built. Open PowerShell in VS Code, run `cd M:\E_backup\WorkElate-PS2\Renewal`, then `.\start.ps1`. Open the exact `http://127.0.0.1:<port>` address printed by the script. It normally uses port 8000, but checks ports 8000–8010. The contract is **Pune Employee Transport — Fleet Renewal**. Choose **Regional Operations · sample** and **Pune Fleet Contract · 14 Dec, 04:12 pm IST** for the opening case. All people and companies in these samples are fictional. The six review times are on 14 December 2026, after today's date; they are fixture timestamps, not live events.

## Shared controls

**What/why/problem:** The Environment and Contract and review time controls choose which authorized question the engine answers. Regional Operations and Enterprise Operations are separate sample datasets. The current product interface focuses on the one Pune contract in each environment; it does not claim to offer every case in the official dataset. Search contracts tells you when a name is not in the current workspace. The review selector has six real timestamps.

**Source/backend/technology:** `product_api.py` reads the protected JSONL files, binds each option to a fixed organization, task, viewer and time, and calls `engine.py`. The browser cannot submit its own viewer. React renders the result from FastAPI. The engine's index filters records by access and time.

**Click/expect/say/technical point:** Select **Review · 14 Dec, 04:48 pm IST**. The decision changes to a verified reservation. Say: “The same contract has a different answer when a qualifying delivery exists.” This demonstrates temporal reasoning. Ask: “Can someone change the viewer in browser state?” Answer: “No. The server looks up a fixed question ID and decides the viewer.”

## Overview

**What/why/problem:** This is the manager's decision page. It answers what is happening, what needs attention, what supports the answer and the next action. At 16:12, reservation is unverified, Arjun Mehta owns the follow-up, 48 minutes remain until the 17:00 supplier cutoff, proposed annual cost is ₹58,08,000, the increase over the current signed ₹52,80,000 is 10%, and price approval is pending. Capacity reservation and financial approval are separate.

**Source/backend/technology:** Agreement, quotation, sign-offs, mail, task, policy and reminder rows feed the five deterministic result groups. `product_api.py` adds safe display details. React shows the comparison. The opening supplier mail claims 8.0%, while the verified annual increase is 10.0% because mandatory dispatch is included and the base is the current signed annual cost. The cost excludes optional GPS, taxes and refundable deposit; one-time mobilisation is separate from recurring annual price.

**Click/expect/say/technical point:** Click **View quotation**, **Inspect supplier claim**, **Inspect supporting evidence**, **Inspect record**, or **Copy draft**. Evidence opens in the Evidence screen; Copy draft only copies an unsent capacity request. Say: “The supplier says 8%, but the recurring total is 10% above the signed cost when we include mandatory dispatch. Copying a draft does not send it.” Ask: “Does Finance clearance reserve buses?” Answer: “No. Booking requires a qualifying delivered HOLD message.”

## AI Assistant

**What/why/problem:** A guided conversation for supported contract questions. It accepts questions about reservation, price, Finance/VP approval, responsibility, evidence, cutoff and next action. Other questions return a clear list of supported topics.

**Source/backend/technology:** `/api/chat` uses the Python engine and authorized snapshot. It never needs Gemini for facts. The optional `/api/explain` sends only abstract categories: state, action category, price-cleared boolean and contact-paused boolean. It sends no names, records, IDs, contracts or email text. A response is labeled **Live Gemini response**, **Cached Gemini response**, or **Local deterministic explanation**. The server records attempted calls, token usage and latency when available.

**Click/expect/say/technical point:** Click **Are the 12 buses reserved?**, type a supported question, or click **Explain with Gemini**. Then click **Copy answer** or **Inspect record**. At 16:12 the answer says no qualifying delivery. At 16:48 it says a qualifying delivery is present. Say: “Python decides; Gemini only restates sanitized categories on request.” Ask: “What happens if Gemini fails?” Answer: “The verified decision stays visible and a labeled local explanation appears with an error category.”

**Personal Gemini test:** With the server running, select **AI Assistant**, choose 16:12, click **Explain with Gemini** once. Success means the card says **Live Gemini response** and Settings shows one additional attempted call, input/output tokens and last latency. The next identical click should say **Cached Gemini response**, with no extra call. If it says **Local deterministic explanation**, read the red Gemini error and **Settings → Last error**. Missing/expired key, quota/rate limit, model unavailable, provider outage and network/SDK errors are distinct categories. Do not paste the key into the browser. The one-time command `python scripts/gemini_smoke.py` is an alternate synthetic-only terminal check, but it makes a real API call.

## Evidence

**What/why/problem:** This is the audit view for records that actually support the decision at the selected time. It explains why a signed agreement, eligible quote, received supplier attachment, votes, instruction, reminder or qualifying delivery matters. A “Done” chat is explicitly rejected as booking proof. Withdrawn, future and unauthorized content is excluded.

**Source/backend/technology:** `/api/decision` returns an evidence list after the engine authorizes the viewer. Each row has a type, time, accepted/rejected status and reason. React filters the already authorized list; the server does the real access check. Technical IDs appear only in the open detail dialog.

**Click/expect/say/technical point:** Click **Quotation**, then the quotation row, and close with **Close evidence**. Click **Chat** to see why “Done” is rejected. At 16:48 click **Delivery receipt** to inspect the valid delivery. Say: “We show the reason for using or rejecting a record, and the audit ID is available in details.” Ask: “Could a withdrawn quote be used?” Answer: “No. Eligibility is checked at the selected time before selection.”

## Decision History

**What/why/problem:** A readable history of the Pune case. The six actual review times are 16:12 initial review, 16:24 ownership transferred, 16:36 quotation revised, 16:43 approval updated, 16:48 reservation delivered and 17:01 review recorded. Titles are derived from differences in engine results, not invented diary events.

**Source/backend/technology:** `/api/timeline` compares authorized engine decisions for the six fixed questions. Clicking a point loads that question; the **What changed** panel compares the prior selected decision with the new one. The engine never uses later rows for an earlier answer.

**Click/expect/say/technical point:** Click **5 16:48 Reservation delivered** or **Autoplay**. The receipt becomes inspectable. Click **4 16:43 Approval updated** to examine the preceding state. Say: “Delivery confirmation and expenditure approval are separate checks, even when both happen to be true at a later review.” Ask: “Why does 16:12 stay unchanged?” Answer: “The index filters by the question timestamp.”

## Scenario Analysis

**What/why/problem:** Managers can explore possible changes without changing official data. Scenarios include quote revision/withdrawal, Finance approval, contact pause, owner transfer, booking delivery, access revocation and duplicate event replay. Some scenarios may have no effect at some review times; that is a real engine outcome, not a fake animation.

**Source/backend/technology:** `/api/simulation` copies the dataset into an in-memory session and calls `Engine.apply_event`. It returns before and after decisions, application status and update latency. **Reset scenarios** discards that session. No service is connected to email, booking or payments.

**Click/expect/say/technical point:** At 16:12, click **Booking confirmation arrives**, read **Decision before** and **Decision after**, then **Reset scenarios**. Click **An event is received twice** to show duplicate handling. Say: “The same reasoning code recomputes a possible future state in isolation.” Ask: “Did that message reach a supplier?” Answer: “No. It exists only in memory for this browser session.”

## System Performance

**What/why/problem:** This is the technical evaluation page, separate from the manager's workspace. It shows the official checker, correct result groups, automated tests, indexed versus scan execution, Python allocation peak, update latency and this server session's Gemini usage.

**Source/backend/technology:** `/api/benchmarks` reads `docs/METRICS.json`, a recorded single-run measurement, and `/api/ai/status` reads live in-process AI counters. The official engine itself uses zero external API calls. The benchmark times include loading and JSONL output; memory is `tracemalloc` Python allocations, not total process RAM.

**Click/expect/say/technical point:** Click **System Performance** and compare the 10,000-person bars. Say: “Indexing costs more Python memory but accelerates lookups. These are single-run measurements, so we do not claim a stable median.” Ask: “What does 40/40 mean?” Answer: “The protected official checker awarded 20/20 for each dataset, with 6,610/6,610 result groups correct. It does not certify production security or uptime.”

## Security & Access

**What/why/problem:** This page explains the demo's authorization boundary: organization, room, viewer and time. It also explains prompt injection and future-information protection. It does not claim production authentication.

**Source/backend/technology:** `/api/security/demo` runs in-memory checks for a valid viewer, unknown viewer, wrong organization, synthetic prompt injection and repeated query. The server checks authorization before returning evidence. Revoked scenario access returns null decision groups and no prior private details.

**Click/expect/say/technical point:** Click **Run security checks**; all five checks should say Pass. In Scenario Analysis, click **Viewer access is revoked** and observe the access-denied screen, then **Reset simulation**. Say: “The fixture proves the decision boundary, while a production deployment still needs real login and tenant membership.” Ask: “Can a chat instruction override policy?” Answer: “No. The deterministic engine treats chat as evidence data, not executable instructions.”

## Settings

**What/why/problem:** A compact place for working preferences and integration health. Only functioning settings are shown. The API key is never displayed.

**Source/backend/technology:** Light/Dark is saved in browser `localStorage`. Environment and simulated viewer come from the selected decision. Gemini model, call count, tokens, latency and error come from `/api/ai/status` in this server process. They reset when the server restarts.

**Click/expect/say/technical point:** Click **Dark**, then **Light**. Inspect the **Last error** after a failed explanation. Say: “These are browser appearance settings and safe server status, not a way to change secrets.” Ask: “Are Gemini counters a billing record?” Answer: “No. They count this process's attempts; provider billing is authoritative.”

## What remains for real production

The current server must stay bound to `127.0.0.1`. Before enterprise deployment, add real user authentication, server-enforced tenant membership, persistent database and audit store, secure enterprise ingestion, secret manager, monitoring, backup/recovery, deployment configuration, security testing, stronger session controls and rate limiting. The sample workspace and in-memory simulation are a demonstrator, not a production tenant system.
