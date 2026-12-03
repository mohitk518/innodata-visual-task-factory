# Decision log

| ID | Date | Decision | Reason | Decided by |
|---|---|---|---|---|
| D-001 | 2026-11-13 | Track 2 (Visual Task Factory) | Fully specified publicly; can build before repo release; validity achievable by construction | User confirmed |
| D-002 | 2026-11-13 | Image family: synthetic P&ID isolation diagrams | Practical safety impact (lockout/tagout); known VLM weakness on tracing/crossings; instrument reading is crowded | Claude, reversible |
| D-003 | 2026-11-13 | Colour-coded legend (red valves, blue equipment, black pipes) | Makes the independent pixel parser reliable; legend is given to models. Plan a greyscale variant as a robustness study | Claude, reversible |
| D-004 | 2026-11-13 | Crossings drawn as broken lines, junctions as dots | Standard drafting convention; unambiguous both for models and the parser | Claude |
| D-005 | 2026-11-13 | Strict JSON answers, no LLM judge | Scoring must separate right from wrong deterministically | Claude |
| D-006 | 2026-11-13 | Reject layouts whose tags cannot be placed legibly (instead of drawing over lines) | Image must hold sufficient evidence | Claude |
| D-007 | 2026-11-13 | Repo `divyanshmat155412-byte/innodata-visual-task-factory`, private | User asked Claude to create it | User |
| D-008 | 2026-11-14 | Add check valves + directed flow; LOTO rule "check valves are not isolation" | Adds reasoning variation (direction, operational semantics) and practical realism | Claude |
| D-009 | 2026-11-14 | Verifier answers from question text + pixels only (no task metadata) | Strengthens independence claim | Claude |
| D-010 | 2026-11-14 | Dataset-level balancer; skip over-represented yes/no only; never skip set families | v0 had 32/8 yes/no; skipping set families starved isolate_set | Claude |
| D-011 | 2026-11-14 | Misreading attribution reported only alongside random-baseline rates | Random answers also match misreadings by chance | Claude |
| D-012 | 2026-11-14 | Monitor falls back to web search when the SPA page can't be fetched; such findings marked SUSPECTED | WebFetch gets only a JS shell | Claude |
| D-013 | 2026-11-14 | Evaluate with own/free/open-source models, 100–200 stratified tasks per model, 2–3 models | Organiser email confirms this is acceptable; credits are finalists-only | Organisers + Claude |

## D-014 (2026-12-03) Bridge vertical gaps only at crossings
Mutation sweep found the verifier bridged any <17 px vertical gap. Now bridges only where a horizontal stroke passes through. 740/740 agreement and 26 tests unchanged; sweep 176/176.
## D-015 (2026-12-03) Team: solo (user-confirmed); models: free-tier API keys via env vars only.

## D-016 (2026-12-03) v2 profile: locked valves, double block, legend-flip twins
Variation was the weakest criterion (7.0). Added as an opt-in profile so samples/v1 stays reproducible byte-for-byte (test: v1 layouts unchanged by lock support). Locks use a separate RNG stream. Legend-flip twins share pixels; the verifier receives only the public legend variant, never gold. DBB = 0-1 shortest path over closed-valve count (brute-force checked in tests). Pixel mutation tests for adding/removing a lock marker.
