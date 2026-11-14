# Submission form drafts

## Prototype brief (705/1024 chars)

IsoFactory is a Visual Task Factory for P&ID isolation reasoning. It procedurally generates piping diagrams (equipment, junctions, crossings, open/closed isolation valves, one-way check valves) and asks the questions a lockout/tagout check depends on: can fluid flow from A to B, what can A reach, what if valve X closes, is A positively isolated (check valves don't count), which single valve isolates A from B. Answers come from the generator graph and are re-derived independently from pixels and question text (740/740 agreement). Each diagram gets single-symbol minimal-pair twins whose answer flips. Answers are balanced; scoring is strict JSON; wrong answers are attributed to specific misreadings.

## Technology stack (377/1024 chars)

Python 3; Pillow (rendering); NumPy + SciPy ndimage (morphological pixel verifier, Hungarian assignment); Tesseract OCR via pytesseract (tag reading); pytest (unit, determinism and pixel-mutation tests); stdlib urllib model adapters for Anthropic, OpenAI-compatible and Gemini APIs (keys from env vars only); JSONL task format; CLI: generate / evaluate / report. No GPU needed.

Update the numbers once model results exist.
