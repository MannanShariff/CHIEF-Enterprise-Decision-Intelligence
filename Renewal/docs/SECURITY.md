# Security and privacy

Questions provide trusted `org`, `viewer`, `task`, and `at`. The engine resolves the task in that organization, checks the viewer's latest room access, then reads the agreement. Missing or revoked grants return five null groups without contract details. Every room lookup includes organization and room; staff lookup includes organization. All records must be recorded by the question time. Effective dates and exclusive access ends receive additional checks.

Email bodies, chat text, titles, and quoted replies are treated as data. Titles cannot override typed lot or parent fields. Chat does not approve spending, and a delivery must satisfy the exact supplier desk and prefix. No LLM, network, real mail, booking, spending, or reminder service is used. API calls and external cost are zero.

The demo prints only authorized decisions and a capacity only supplier draft. It does not print restricted details after a simulated revocation. Run `python -m unittest discover -s tests -v` for privacy and changed data checks.

The product API accepts existing question IDs, rather than arbitrary viewer IDs or times. Evidence and price detail are built only after `Engine.answer` confirms authorization. The timeline exposes only question IDs and timestamps and returns no points for a denied selection. A revocation simulation omits the prior private decision from its response. Simulated updates are isolated in memory by an HTTP-only session cookie. The browser clears task-specific chat and evidence when the selected question changes.

The Gemini prompt contains only synthetic category labels. The browser never receives the key. The model cannot change a decision or generate a supplier draft. Output is screened for invented numbers, addresses, or record IDs; failures fall back to local text. The key stays in `.env` or the server process environment and is excluded from the package.

This is a **local fictional demo**, without real user authentication. Selecting a different question may switch the simulated viewer carried by that question. Production use requires authenticated identity binding, durable session storage, CSRF controls, event ingestion validation, and an audit trail. Start the app on `127.0.0.1` only.
