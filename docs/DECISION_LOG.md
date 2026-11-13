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
