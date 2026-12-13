# CHIEF judge demonstration

## Before presenting

Open VS Code PowerShell. Run:

```powershell
cd M:\E_backup\WorkElate-PS2\Renewal
.\start.ps1
```

Open the exact URL printed by the script. It picks the first free port from 8000–8010. Select **Regional Operations · sample** and **Pune Fleet Contract · 14 Dec, 04:12 pm IST**. This is a fictional, future-dated sample, and all scenario actions are simulations. Keep the terminal open. For a fresh setup on another machine, first run `.\setup.ps1`.

## A. 30-second introduction

“CHIEF means Enterprise Decision Intelligence. It turns scattered company records into a decision you can inspect. In this sample, a manager must know whether twelve buses are reserved, whether a new price is approved, and what to do before a supplier cutoff. CHIEF checks the exact evidence, the review time and the viewer's permissions. The Python engine decides the facts; Gemini may explain them in plain language. This demo is a local sample workspace, not a live booking system.”

## B. Three-minute product demonstration

1. **Overview:** Point to **Reservation unverified**, **48 min**, ₹52,80,000 current cost, ₹58,08,000 proposed annual and **10.00%** increase. Say: “At 4:12, a ‘Done’ chat is insufficient. We need a delivered reservation message. The proposed price is a separate approval.”
2. Click **Inspect supporting evidence**, then **Chat**, then its record. Say: “This record is visible but rejected as booking proof.” Close the dialog with **Close evidence**.
3. Click **Decision History**, then **5 16:48 Reservation delivered**. Say: “Now the qualifying delivery is present. The earlier answer remains unchanged because it cannot see later records.” Click **Inspect delivery** to view the authorized receipt.
4. Click **AI Assistant**, then **Are the 12 buses reserved?** Say: “This answer is from the verified Python engine.” Click **Explain with Gemini** only if the organizer's shared key is still valid and you want to spend one API call. Point out **Live Gemini response** versus **Local deterministic explanation**.
5. Click **Scenario Analysis**, select **Pune Fleet Contract · 14 Dec, 04:12 pm IST**, click **Booking confirmation arrives**, then **Reset scenarios**. Say: “A possible change is computed in memory; no real message is sent.”

## C. Five-minute technical demonstration

Perform B, then:

6. Click **Security & Access → Run security checks**. Five Pass results show valid viewer access, unknown-viewer and cross-organization denial, prompt-injection resistance and repeated-answer stability.
7. Click **System Performance**. Say: “The protected checker gives 20/20 plus 20/20, 6,610 correct groups. The indexed 10,000-person run is faster than scanning but uses more Python memory. These are single runs.”
8. Click **Settings**. Show model name, session API calls and tokens without exposing a key. Explain that counters reset with the server.

## D. Ten-minute extended demonstration

Perform C, then compare 16:12 → 16:24 → 16:36 → 16:43 → 16:48 → 17:01 in **Decision History**. At each point, read **What changed**. In **Evidence**, inspect the quotation and Finance sign-off, explaining that votes apply to the exact quote version. In **Scenario Analysis**, try **Supplier revises the quotation**, **Responsibility is transferred**, and **An event is received twice**, resetting between examples. Demonstrate **Viewer access is revoked**, then **Reset simulation**. Finish with the official terminal check below.

## E–G. Click sequence, spoken lines and expected output

| Click | Say | Expect |
| --- | --- | --- |
| Overview, opening review | “At 4:12, booking is unverified.” | Reservation unverified; 48 minutes; price approval Pending |
| View quotation | “This is the eligible revision, with the audit ID in details.” | Evidence screen and quotation dialog |
| Chat filter, rejected chat | “Done does not prove delivery.” | Rejected reason and timestamp |
| Decision History, 16:24 | “Responsibility moved.” | Owner changes |
| Decision History, 16:36 | “A new eligible quote changes the price basis.” | Quotation/annual cost change |
| Decision History, 16:43 | “Approval changes for the exact version.” | Approval change |
| Decision History, 16:48 | “The qualifying delivery is now present.” | Inspect delivery; verified receipt |
| AI Assistant, suggested question | “This answer comes from Python.” | Verified text and evidence buttons |
| Explain with Gemini | “Gemini only phrases sanitized categories.” | Live, cached or clearly labeled local result |
| Scenario Analysis, Booking confirmation arrives | “This is an isolated what-if.” | Before/after result |
| Reset scenarios | “The original sample is restored.” | Scenario result cleared |
| Security & Access, Run security checks | “The server enforces access.” | Five Pass results |
| System Performance | “Correctness and speed are separately measured.” | 40/40, 6,610/6,610, recorded benchmark bars |

## H. If Gemini fails

Keep presenting. The verified answer remains available in **AI Assistant**. The explanation card says **Local deterministic explanation** and shows a categorized error. **Settings** shows **Last error**. Possible causes include expired/invalid key, model unavailability, quota/rate limit, provider outage or network failure. Do not paste the key into a slide or browser. If needed, run `python scripts/gemini_smoke.py` once; it uses a synthetic prompt and records model, latency and token usage. Avoid repeated attempts against the shared key.

## I. If the frontend fails

Run `.\setup.ps1` to rebuild, then `.\start.ps1`; open the printed local URL. If port 8000 is occupied, the script chooses another. The official Python evaluation works without the browser, Gemini or installed frontend packages.

## J. Terminal-only official demonstration

In VS Code PowerShell, in `Renewal`:

```powershell
python starter.py data/1000/renewal > pilot.jsonl
python check.py renewal 1000 pilot.jsonl
python starter.py data/10000/renewal > rollout.jsonl
python check.py renewal 10000 rollout.jsonl
python -m unittest discover -s tests -v
python scripts/verify_archive.py
```

Expected checker output: pilot **20.00/20, PASS**, rollout **20.00/20, PASS**; total **6,610/6,610** correct groups. The current suite has 26 passing tests. `verify_archive.py` should report `protected_count: 30` and `all_match: true`. No external API is required for these commands.

## K. Technical interview questions and simple answers

1. **What is CHIEF?** A workspace that turns business records into verified, time-aware decisions.
2. **What does it support today?** The fleet procurement renewal sample. The architecture can be adapted, but other workflows are not implemented.
3. **What is the central question?** Whether capacity is reserved, whether price is approved and what action follows.
4. **Why does a company need it?** Decisions are often spread across contracts, email, chat, tasks and approvals.
5. **What is the source of truth?** The deterministic Python engine applied to the protected JSONL records.
6. **Does Gemini decide?** No. It only explains safe abstract categories when asked.
7. **What is temporal reasoning?** Answering from records valid at the selected time, without using future data.
8. **How are records organized?** By table, organization, room, ID and time fields.
9. **What is indexing?** Prebuilt lookup structures that avoid rescanning every record for every question.
10. **What is the cost of indexing?** More Python memory for faster queries.
11. **What do the benchmarks measure?** Single full runs including load and JSONL output, plus Python allocation peak and update latency.
12. **Is the peak total RAM?** No. It is `tracemalloc` Python allocations, not process RSS.
13. **Why is the claimed increase checked?** The supplier's statement may use another base. The engine compares proposed recurring annual cost with current signed annual cost.
14. **What is the opening increase?** ₹5,28,000 or 10% over ₹52,80,000.
15. **Is mobilisation recurring?** No. It is a one-time cost, separate from annual recurring price.
16. **Are optional GPS and taxes included?** No. The opening calculation excludes them as described in the sample.
17. **Does “Done” mean booked?** No. Chat text is not proof of a delivered reservation.
18. **What proves booking?** A timely delivered HOLD message to the agreement desk from an eligible sender.
19. **What happens at 16:48?** A qualifying delivery becomes available and the reservation is verified.
20. **Does reservation approve expenditure?** No. Finance and policy checks remain separate.
21. **How is approval checked?** Against the exact eligible quotation and applicable policy/sign-offs.
22. **What if a quotation is withdrawn?** It stops being eligible at the relevant time.
23. **What if a new quotation arrives?** The engine selects the eligible revision and recomputes price and approval.
24. **How is ownership transferred?** A valid accepted handoff changes the responsible person.
25. **How are reminders handled?** The engine proposes/reads reminder state; it does not send a real reminder.
26. **How are duplicates handled?** Replayed duplicate events are idempotent and do not create a second change.
27. **What is a room?** An access boundary for related enterprise records in the sample data.
28. **Can one organization see another's records?** No. The engine filters by organization before returning evidence.
29. **Can the browser choose a different viewer?** No. The server resolves the fixed question's viewer.
30. **What happens after revocation?** All five decision groups become null, and the response omits prior private details.
31. **Can future evidence leak into a past answer?** No. Time eligibility is checked for each answer.
32. **What is the prompt-injection check?** A synthetic chat instruction is added; it does not alter the deterministic decision.
33. **What is sent to Gemini?** Only abstract state/action labels and two booleans.
34. **Are contracts or emails sent to Gemini?** No. The prose request excludes source text, IDs, names and amounts.
35. **What happens on Gemini failure?** A labeled local explanation appears; verified facts are unchanged.
36. **Why cache Gemini explanations?** Identical safe requests reuse prose and save calls/tokens.
37. **What does 40/40 mean?** Official checker score across pilot and rollout, not production certification.
38. **What does 6,610/6,610 mean?** Every checked result group across the two datasets matched the official expected result.
39. **Can the app make a real booking?** No. It is read-only except in-memory scenarios and clipboard copy.
40. **What is needed for production?** Real auth/tenant membership, persistent data and audit logs, ingestion, monitoring, backups, secret management, deployment and security testing.
41. **Why bind only to localhost?** The demo has no production login, so it must not be exposed publicly.
42. **What if the model key expires?** The official engine and browser's verified answers continue to work offline.
