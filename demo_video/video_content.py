"""Narration and real-app action plan for the single CHIEF demonstration."""

SCENES = [
    {
        'id': '01_intro', 'title': 'CHIEF | Clarity in every decision', 'mode': 'app',
        'actions': ['overview'],
        'narration': (
            'Meet CHIEF, Enterprise Decision Intelligence. Every business decision depends on records scattered across contracts, email, chat, quotations, policies, tasks and approvals. '
            'Finding a message is easy; knowing whether that message is valid at a particular time, for a particular person, is much harder. '
            'CHIEF turns those fragmented records into a verified decision, shows the evidence behind it, and recommends the next safe action. '
            'This is the real running application, using the fictional fleet procurement case supplied for Problem Statement Two. '
            'Everything you see in the product demonstration comes from the working React interface and Python backend.'
        ),
    },
    {
        'id': '02_story', 'title': 'The five o’clock business problem', 'mode': 'app',
        'actions': ['overview', 'scroll_overview_mid', 'scroll_overview_bottom', 'scroll_top'],
        'narration': (
            'A Pune plant needs twelve buses for night-shift employees. The supplier can hold that capacity only until five P M. '
            'Leena Das, the procurement lead, needs a reliable answer before the cutoff. Arjun Mehta originally owns the reservation follow-up; Nisha Paul later receives an accepted handoff. '
            'Neha Iyer handles Finance clearance, while Vikram Shah is the vice president whose approval and contact instructions also matter. '
            'The supplier says the price increase is eight percent, but an internal chat simply saying Done cannot prove that the capacity desk received a valid booking request. '
            'Leena needs to know whether buses are reserved, what the real recurring price increase is, whether that exact quote is approved, and who should act. '
            'The supplied ZIP contains two independent fictional JSON and JSONL environments, sized for one thousand and ten thousand employees, plus the task guide and official checker.'
        ),
    },
    {
        'id': '03_architecture', 'title': 'How the decision is verified', 'mode': 'diagram',
        'actions': [],
        'narration': (
            'Here is the actual design. The Python loader reads the official JSONL records. An indexing stage builds lookups by organization, room and record identity, like the index at the back of a textbook. '
            'For every question, the engine checks the selected viewer and timestamp, finds only eligible evidence, applies deterministic rules, calculates money using exact arithmetic, and returns five result groups: agreement, price, approval, follow-up and next action. '
            'FastAPI exposes these verified results to the React interface. An event can refresh the relevant indexes, and duplicate events are ignored. '
            'Gemini sits off to the side as an optional prose layer. It receives only abstract state and action categories and two booleans; it never sees source records or determines official answers. '
            'The official checker runs fully offline, so a model outage cannot alter correctness.'
        ),
    },
    {
        'id': '04_overview', 'title': 'A manager’s first decision', 'mode': 'app',
        'actions': ['overview', 'scroll_overview_mid', 'inspect_supplier_claim', 'close_dialog', 'scroll_overview_bottom', 'scroll_top'],
        'narration': (
            'We begin in Regional Operations, the one-thousand-employee sample, at four twelve P M. The reservation is unverified and the supplier cutoff is forty-eight minutes away. '
            'CHIEF recommends a capacity-only hold request for human review. Arjun Mehta is the current owner, and the price is still pending approval. '
            'The original agreement is forty-eight lakh rupees. The current signed annual cost is fifty-two lakh eighty thousand. The new recurring annual cost is fifty-eight lakh eight thousand, an increase of five lakh twenty-eight thousand, or ten percent. '
            'Why does that differ from the supplier’s eight-percent claim? Mandatory dispatch is part of the recurring cost. One-time mobilisation belongs in the first-year total, while optional GPS, taxes and the refundable deposit are excluded from this comparison. '
            'Finance and vice-president votes, policy limits, contact restrictions, reminder owner and delivery evidence appear below. The unsent supplier draft can be copied, but CHIEF does not send it. '
            'Capacity reservation and spending approval are deliberately separate decisions.'
        ),
    },
    {
        'id': '05_evidence', 'title': 'Evidence you can inspect', 'mode': 'app',
        'actions': ['evidence', 'open_agreement', 'close_dialog', 'open_quotation', 'close_dialog', 'open_chat', 'close_dialog', 'evidence_all'],
        'narration': (
            'The Evidence screen shows records that this viewer is allowed to see at the selected review time. Open the signed agreement to see the source of the lot and cutoff. '
            'The latest effective amendment and eligible quotation establish the current terms. Supplier mail links a received attachment to that quotation. Policy, Finance sign-off, vice-president sign-off and vice-president instruction each support a different control. '
            'An accepted ownership handoff, delivery receipt and reminder ledger appear when they are relevant. Their technical IDs live inside details for auditability, not as dashboard labels. '
            'Now inspect the rejected chat record. A message saying Done is visible, but it is not a delivered HOLD message addressed to the agreement desk. '
            'The engine also rejects withdrawn, outdated, future and unrelated-organization records. This is why CHIEF can explain not just which answer it chose, but why tempting alternatives did not count.'
        ),
    },
    {
        'id': '06_history', 'title': 'Six real review times', 'mode': 'app',
        'actions': ['history', 'history_1', 'history_2', 'history_3', 'history_4', 'history_5', 'history_6', 'history_5', 'inspect_delivery', 'close_dialog'],
        'narration': (
            'Decision History replays six actual questions for the same Pune case. At four twelve, the initial review has no qualifying reservation delivery. '
            'At four twenty-four, responsibility transfers. At four thirty-six, the eligible quotation changes. At four forty-three, the approval state changes for the exact quote. '
            'At four forty-eight, a qualifying delivery is available and the reservation becomes verified. The delivery record has its own timestamp; four forty-eight is the time of this review, not an invented delivery time. '
            'At five oh one, the final review still uses its own time-specific evidence. Select any point and the comparison panel shows what changed from the previous selection. '
            'The engine never borrows a later email to answer an earlier question. This is temporal reasoning in ordinary language: ask what was knowable then. '
            'Even when reservation is verified, CHIEF checks price authorization separately. The timeline labels are computed from real changes, not written as a fictional event diary.'
        ),
    },
    {
        'id': '07_assistant', 'title': 'Verified answers, optional AI prose', 'mode': 'app',
        'actions': ['assistant', 'ask_booking', 'ask_price', 'ask_finance', 'ask_owner', 'ask_cutoff', 'ask_rejected', 'ask_unsupported', 'gemini'],
        'narration': (
            'The AI Assistant is a guided business conversation, not an unrestricted chatbot. We can ask whether twelve buses are reserved, why the price increase is higher, whether Finance approved the quotation, who owns the reservation, what to do before the cutoff, and why an earlier message was rejected. '
            'Each answer comes from the authorized Python decision for the selected time. Evidence links open the exact supporting record, and the answer can be copied. '
            'An unrelated weather question receives an honest scope message instead of an invented answer. '
            'The Explain with Gemini button is optional and explicit. When available, it turns sanitized abstract categories into short prose. The screen labels live, cached and local fallback explanations differently. '
            'The key remains on the server. No contract, person, amount, email or dataset record is sent to Gemini. '
            'If the provider fails, the verified result remains available and a categorized local fallback appears. API calls, tokens, latency and estimated cost are tracked separately from official evaluation.'
        ),
    },
    {
        'id': '08_scenarios', 'title': 'Eight safe what-if scenarios', 'mode': 'app',
        'actions': ['scenario', 'sim_new_quote_revision', 'sim_withdraw_quote', 'sim_finance_approval', 'sim_vp_pause', 'sim_accepted_handoff', 'sim_valid_delivery', 'sim_duplicate_replay', 'sim_access_revocation', 'sim_reset'],
        'narration': (
            'Scenario Analysis uses the same decision engine in an isolated in-memory workspace. We reset between examples so each starts from the opening case. '
            'A supplier quotation revision changes the eligible price. Withdrawal removes a quotation from consideration. Finance approval adds a vote for the exact quote. '
            'A vice-president pause changes the supplier-contact rule. An accepted handoff moves responsibility. A qualifying booking delivery changes the reservation evidence and next action. '
            'A duplicate event is ignored: idempotency simply means the same event does not produce a second effect. Finally, viewer access is revoked, and private decision groups disappear. '
            'The before and after panels show the recomputed outcome, not a canned animation. Some changes may have no effect at a given time because the policy or current evidence already determines the answer. '
            'Reset restores the original sample. No scenario sends email, reserves a bus, approves expenditure or dispatches a reminder.'
        ),
    },
    {
        'id': '09_rollout', 'title': 'The independent ten-thousand-person environment', 'mode': 'app',
        'actions': ['switch_rollout', 'overview', 'evidence', 'history', 'history_5', 'assistant', 'ask_booking'],
        'narration': (
            'Now we explicitly switch to Enterprise Operations, the ten-thousand-employee sample. This is an independent dataset supplied to test the same rules at a larger scale; switching environments is not a business event. '
            'The interface loads its own opening question, contract records and six review times. In this provided Pune case, the opening business figures happen to match the smaller fixture, but record identities and the broader dataset are separate. '
            'The same Overview, Evidence, Decision History and Assistant screens work here without a second implementation. We can inspect this environment’s eligible sources, select its four forty-eight review and ask the booking question again. '
            'The point is not a hardcoded dashboard answer. The Python engine reads the selected dataset, indexes its records, enforces the selected question’s viewer and time, then recomputes the five verified result groups. '
            'The official checker evaluates every question in both datasets, far beyond the single contract highlighted in this product interface.'
        ),
    },
    {
        'id': '10_security', 'title': 'Security boundaries', 'mode': 'app',
        'actions': ['security', 'run_security', 'scenario', 'sim_access_revocation', 'sim_reset'],
        'narration': (
            'Security and Access explains the boundaries actually implemented. An answer belongs to an organization, a room, a fixed simulated viewer and a review timestamp. '
            'The server authorizes before returning evidence. Unknown viewers and cross-organization requests produce null decisions. Future and withdrawn information is excluded from earlier reviews. '
            'Run Security Checks to see five synthetic checks, including a prompt-injection record that does not change the deterministic answer, and a repeated request that returns the same result. '
            'In Scenario Analysis, revoking access removes the protected decision details from the response. '
            'Gemini receives sanitized categories, and its API key is stored server-side, outside browser state and recordings. '
            'These are local sample security boundaries, not a substitute for production login. A real enterprise deployment still needs authenticated users, server-enforced tenant membership, persistent audit logs, secure secrets, monitoring and independent security testing.'
        ),
    },
    {
        'id': '11_performance', 'title': 'Correctness and measured performance', 'mode': 'app',
        'actions': ['performance', 'scroll_performance_bottom', 'scroll_top'],
        'narration': (
            'System Performance keeps engineering metrics away from the manager’s main dashboard. The official correctness checker reports twenty out of twenty on the one-thousand-person dataset and twenty out of twenty on the ten-thousand-person dataset: forty out of forty for this correctness component. '
            'All six thousand six hundred and ten checked result groups match, and twenty-six automated tests pass. Official evaluation makes zero external AI calls. '
            'The recorded local benchmark compares scanning with indexed lookup. At one thousand employees, full execution was zero point five three eight nine seconds for scanning and zero point four two nine eight seconds for indexing, about one point two five times faster. '
            'At ten thousand employees, it was sixteen point five nine zero five versus seven point three five five one seconds, about two point two six times faster. '
            'Indexing spends more Python memory to avoid repeated scans; it does not save memory. These are single-run measurements, not a guaranteed production latency. '
            'Gemini inference counters are separate, and provider billing remains the authoritative cost record.'
        ),
    },
    {
        'id': '12_settings', 'title': 'Preferences and integration status', 'mode': 'app',
        'actions': ['settings', 'theme_dark', 'theme_light'],
        'narration': (
            'Settings contains only working preferences and safe status information. Light and dark themes change immediately, and the choice persists in this browser. '
            'The screen identifies the selected sample environment, contract and simulated viewer. It also shows whether Gemini is configured, the chosen model, attempted calls in this server session, input and output token counts, last response latency and last error. '
            'The API key is never displayed. A server restart resets these in-memory counters, so they are not a billing ledger. '
            'The product remains a local read-only sample with isolated simulations. It is an adaptable decision architecture, but live Gmail, Outlook, Slack, Teams, document management, persistent databases, production authentication and real-time enterprise ingestion are future integrations, not features being claimed today.'
        ),
    },
    {
        'id': '13_close', 'title': 'Verified decisions. Explainable evidence.', 'mode': 'app',
        'actions': ['overview'],
        'narration': (
            'CHIEF can reduce manual searching, clarify responsibility, reveal pricing discrepancies, prevent decisions based on stale information, and make evidence visible before action. '
            'It also avoids unnecessary AI calls because the deterministic engine does the factual work. '
            'The next engineering steps are real authentication, tenant enforcement, durable data and audit trails, secure ingestion, monitoring, backups and deployment testing. '
            'Today, this working sample demonstrates the core idea: CHIEF does not simply tell organizations what happened. It verifies what is true, identifies what changed, and recommends what should happen next. '
            'CHIEF. Enterprise Decision Intelligence. Clarity in every decision.'
        ),
    },
]
