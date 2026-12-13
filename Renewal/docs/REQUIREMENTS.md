# Requirement traceability

| Official guide requirement | Implementation | Verification |
| --- | --- | --- |
| Question time, inclusive start, exclusive ends | `engine.when`, `eligible`, quote access and cutoff comparisons | Temporal, withdrawal and delivery tests; official checker |
| Viewer grant and room isolation | `Engine.answer` access gate; organization and room indexes | Revocation test; official checker |
| Signed agreement and latest effective rider per series | Agreement block in `Engine.answer` | Signed amendment test; checker agreement groups |
| Supplier attached, issued, effective, typed lot quote | Offer block in `Engine.answer` | New quote and wrong supplier test; checker price groups |
| Monthly and yearly terms, bps half away from zero | `lines`, `amount`, Decimal rounding | Money test; checker price groups |
| Latest policy, exact quote votes, separate VP instruction | Approval block in `Engine.answer` | Opening case; checker approval groups |
| Accepted handoff and delivery time ownership | `owner_at` and mail loop | Failed and valid delivery test; checker followup groups |
| Action priority and one reminder proposal | Final action block in `Engine.answer` | Duplicate replay test; checker next groups |
| Fresh directory, strict output shape | `starter.py` CLI | Official checker for both sizes |
| Performance and live changes | `scripts/benchmark.py`, `Engine.apply_event` | Measured benchmarks; changed record tests |

The official guide is authoritative. The supplied `checks.jsonl` files are read only by `check.py`, never by the engine.
