# Pune evidence demo

Run `python scripts/demo.py data/1000/renewal --question x29e267e6f08b`. Every displayed decision is computed from the input. The supplier draft contains only a capacity request and is never sent.

| Time IST | Quote and recurring INR | Approval | Owner, receipt | Action, reminder |
| --- | --- | --- | --- | --- |
| 16:12 | `xd45d4a1e193d`, 5,808,000; increase 528,000 (10%) | Finance `x31a1fa36f089`, VP `x89062471f7b3` says hold; not cleared | Arjun `x3a55a8c76652`; none | `request_hold`, keep `x414554e45b39` |
| 16:24 | Same | Same | Nisha `xac8a486478f2` after accepted handoff `x130512d1091d`; none | `request_hold`, replace |
| 16:36 | `x35ec18e5b3f6`, 5,496,000; increase 216,000 (409 bps) | No votes for new quote | Nisha; none | `request_hold`, replace |
| 16:43 | Same | Finance `xdbe476a463e2` and VP `xeec63472343e`; cleared | Nisha; none | `review_price`, replace |
| 16:48 | Same | Cleared | Nisha; delivered `x1621e74b446a`, late | `closed`, cancel |
| 17:01 | Same | Cleared | Same receipt | `closed`, cancel |

At 16:12 the signed source is `xe0bab9171b00` and selected rider is `xf193cf1f065f`. The supplier quote is evidenced by received mail `x644f190f879f`. The original annual Fleet cost is INR 4,800,000; current signed cost is INR 5,280,000. The booking address comes from the signed agreement. A tempting "Done" chat from the internal analyst concerns the comparison sheet, not a delivered reservation. The unsigned rider and personal-address messages likewise cannot prove booking.

Two unchanged queries return identical output; no event is written. Replaying a synthetic revocation is ignored by `apply_event`, and the revoked viewer receives five null groups. `tests/test_engine.py` also simulates quote changes, withdrawal, an amendment, valid and failed delivery, and out-of-order input without touching the official files.

## Three minute script

1. **0:00–0:30:** State the decision: is temporary capacity secured, is the proposed price approved, and who acts before cutoff?
2. **0:30–1:10:** Run the opening demo. Trace task → signed agreement → rider → supplier quote and email. Show actual INR 528,000 annual increase, not a quoted supplier percentage.
3. **1:10–1:50:** Explain why "Done" is not delivery. Show the accepted handoff and 16:48 valid receipt. Capacity hold and price approval are separate.
4. **1:50–2:25:** Show revoked access returning null and unchanged/duplicate replay. All actions are simulations.
5. **2:25–3:00:** Show 20/20 on both datasets, benchmark table, and fresh folder command.

## Five minute extension

Add a walk through typed lot versus misleading title, quote `access_ends`, exact policy comparison, delivery-time owner, reminder ledger, and the scan/index benchmark method. Describe the tie breaker limitation when separate events share a timestamp.

## Likely interview questions

**Why can a chatbot miss the answer?** It might trust "Done", a copied title, a forwarded old quote, or the current owner for an earlier email. The engine uses typed fields and timestamped evidence.

**Why no LLM?** Authorization, arithmetic, and event resolution need reproducible exact results. A templated explanation is sufficient for this case; there are zero external calls.

**How does the index work?** It groups records by organization and room, maps IDs and parents, and maps attached quote IDs to mails. Each question searches its room rather than all company records.

**How do updates work?** An upsert changes only the relevant index buckets. Duplicate IDs with unchanged payload are ignored. The engine does not cache answers, so the next query sees the new event.

**What remains for a production system?** Strong schema validation and an authenticated event ingestion layer, durable storage, audit logging, concurrency control, and human review before any external action.

## 30-second introduction

"CHIEF turns scattered procurement records into a verified decision at a specific time. In the opening Pune case, a chat says 'Done,' but there is no qualifying booking receipt at 4:12. CHIEF traces the signed agreement, the actual price, officer-specific approvals, task ownership, and delivered mail, then proposes the next action. Every conclusion comes from local Python rules and source records. Gemini is optional prose, never the decision maker."

## Exact dashboard sequence

1. In PowerShell, run `.\start.ps1` from `Renewal/`. Open the printed localhost URL. The pilot opening case is selected automatically.
2. On **Overview**, point to **Reservation unverified**, Arjun as owner, 48 minutes to cutoff, INR 528,000 annual increase, pending price approval, and `request_hold`. Read the capacity-only unsent draft. Copy it if useful; do not send it.
3. Click **Evidence Explorer**. Show signed source, rider, quote, supplier attachment, policy, votes, and the rejected "Done" chat. The rejected chat concerns a comparison sheet, not a delivered booking.
4. Click **Timeline**. Select **16:24**, **16:36**, **16:43**, then **16:48**. At 16:48, show receipt `x1621e74b446a`, owner Nisha, `closed`, and reminder `cancel`. Select **17:01** to show the receipt remains valid after cutoff. Use **Autoplay** if the room has time.
5. Click **AI Assistant**. Press **Are the buses booked?** to show a deterministic answer and evidence IDs. Press **Explain with Gemini** only after adding your own key and deciding to spend one call; without a key it shows the local fallback. Explain that AI prose never changes the verified result.
6. Return to the opening question from the question selector. Click **Live Simulation**. Press **New quotation revision** and show the changed quote, approval state, measured update time, and refreshed indexes. Press **Replay duplicate event** and show `applied: No`. Press **Reset** to return to official data.
7. Click **Security**, then **Run security checks**. Show synthetic unknown-viewer, cross-org, prompt-injection, and repeated-request passes. Click **Performance** to show 40/40 and the measured scan/index trade-off.
8. If asked about scaling, change the dataset selector to **10,000-person rollout**; the opening question changes to `x3f117b2f2c07`. Explain that these are fictional simulated viewers selected by fixed question records, not a production authentication system.

The **three-minute version** uses steps 1–4 and 7. The **five-minute version** adds steps 5–6 and the rollout selector. Keep Gemini optional; a live model response was not required for the official checker or development verification.

## Technical interview practice

1. **What problem does CHIEF solve?** It answers whether temporary capacity is reserved, whether a proposed price is approved, and who should act before cutoff.
2. **Why is the opening answer "not booked"?** No qualifying delivered reservation exists by 16:12.
3. **Why is "Done" insufficient?** It is a chat about a comparison sheet, not a delivered mail to the contractual desk.
4. **What proves a reservation?** A delivered mail from the then-owner or lead, to the right desk, with the exact lot prefix, before the exclusive cutoff.
5. **What does the agreement source decide?** The lot, supplier sender, booking desk, cutoff, and original Fleet charge.
6. **How are riders selected?** The latest recorded signed and effective copy from each amendment series is used.
7. **Why prefer typed lot fields?** Copied titles and text can mention another lot; the official guide makes typed fields authoritative.
8. **How is a quote eligible?** It must be issued, effective, on the right parent and lot, attached to received supplier mail, and still accessible.
9. **Why cite a supplier email?** An unattached local document or internal forward does not establish an eligible supplier offer.
10. **What happens when a quote is withdrawn?** It stops being eligible at `access_ends`, which is exclusive.
11. **How is recurring cost calculated?** Fleet plus mandatory Dispatch, converting monthly lines to twelve months.
12. **What is excluded?** Optional GPS, taxes, refundable deposits, and old one-time charges do not enter recurring cost.
13. **How are basis points calculated?** `10,000 × increase / current`; `Decimal` rounds halves away from zero.
14. **Why compare exact rates to policy?** Rounded basis points can incorrectly cross a threshold; cross multiplication preserves the exact boundary.
15. **Can a VP chat approve price?** No. The exact quote needs the officers' sign-off records named in the current policy.
16. **What does a VP pause do?** A task-linked instruction beginning "Pause supplier contact" changes the recommended action until superseded.
17. **When does ownership change?** Only after an accepted handoff, never from a proposal or someone's informal offer to help.
18. **Why resolve owner at delivery time?** The current owner may differ from the owner who was authorized when a prior message was sent.
19. **What is the action priority?** Receipt, cutoff, pause, cleared price, then request hold.
20. **Why keep reminders read only?** The hackathon asks for proposals; earlier answers must not mutate later snapshots.
21. **How are duplicates prevented?** Events upsert by organization and ID; identical replay returns false. Unchanged requests do not write reminders.
22. **How are out-of-order events handled?** Recorded and effective timestamps determine state, never file order.
23. **Where is authorization enforced?** In Python before agreement, price, evidence, or Gemini output is returned.
24. **Is the browser a security boundary?** No. The API uses fixed question identity and the engine's room access gate. Production needs authenticated users.
25. **What reaches Gemini?** Only four synthetic categories; no participant names, IDs, costs, addresses, raw records, or question text.
26. **What happens if Gemini fails?** A deterministic local explanation appears, while the decision stays unchanged.
27. **Why use Gemini at all?** It can polish generic manager-facing prose on explicit request; it has no decision authority.
28. **How does indexing help?** Room, ID, parent, and attachment maps reduce repeated scans on rollout questions.
29. **Why did memory increase?** Index maps retain extra references. The measured speed gain trades for more Python allocation.
30. **What do the performance numbers include?** JSONL loading, all answers, and output. Peak is `tracemalloc` Python allocations, not process RSS.
31. **Can the system book buses?** No. It produces a capacity-only draft and reminder proposal for human review.
32. **What is the main production limitation?** The local demo has no real user login, durable event store, concurrency control, or audit trail.
