# Architecture

`starter.py` reads a fresh directory of JSONL files and writes one strict JSON object per question. `engine.py` resolves all five groups offline. The official `check.py` and source datasets remain untouched.

The indexed mode builds mappings by `(table, org, room)`, `(table, org, id)`, document parent, and attached file. The baseline uses the same `Engine.answer` rules but scans those tables. Record order has no meaning: all state choices use parsed offset aware timestamps and IDs as deterministic tie breakers.

Authorization occurs before any contract or room evidence is returned. A question's trusted organization resolves the task and room. The latest access event for that viewer and room decides whether the five groups are populated. There is no answer cache shared between viewers.

The signed agreement supplies the schedule, supplier address, booking desk, and cutoff. The latest recorded and effective signed amendment per series changes current cost. Quote selection requires status, parent, typed lot, effective time, access window, and a received attachment from that supplier. Money parsing uses whole INR and Decimal rounding for basis points. Exact cross multiplication compares the rate with policy limits.

The latest policy identifies the actual VP and finance officers. Votes are scoped to the exact quote. A separate task linked VP chat determines a contact pause. Ownership is resolved separately at question time and each candidate delivery time. Only a delivered mail with the exact prefix, destination, authorized sender, and time window is a receipt. Actions and reminder proposals are read only.

`Engine.apply_event` upserts by `(org,id)`. A duplicate event returns `False`; a replacement removes and reindexes the old record. Only affected lookup buckets change. No stored answer can become stale. Official JSONL files are never modified.

## Limitations

The supplied schema does not define an event sequence for two different IDs at exactly the same timestamp. This engine uses the lexicographically larger ID as a stable tie breaker. `tracemalloc` figures cover Python allocations, not total process memory. The reminder API is a proposal only; there is no external scheduling or sending integration.

The reattached original `WorkElate-Both-Participants.zip` is retained at the workspace root. `scripts/verify_archive.py` compared SHA-256 hashes for 30 protected PS 2 files, including both datasets, checker, fingerprints, and reference documents; all matched. No `Mira/` folder is extracted. The verification manifest is `docs/ARCHIVE-VERIFICATION.json`.

The optional product API (`product_api.py`) serves decisions from the same `Engine` class. Its selector accepts IDs of questions already present in a chosen local dataset; it does not accept a client supplied viewer or timestamp. Simulations use per-session copies of the tables and `Engine.apply_event`. The React frontend uses only the API's authorized response. The optional `product_ai.py` receives coarse synthetic categories after authorization and cannot influence results.
