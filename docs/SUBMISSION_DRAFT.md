# Submission form drafts

## Prototype brief (883/1024 chars) — v2, 2026-12-04

IsoFactory is a Visual Task Factory for P&ID isolation reasoning. A seeded generator draws piping diagrams (equipment, junctions, crossings, open/closed valves, one-way check valves, locked valves) in three visual styles and asks lockout/tagout questions: can fluid flow from A to B, what can A reach, what if valve X closes, which open valves would isolate A from B, is there double block isolation. Single-symbol twin images and legend-flip twins (byte-identical image, inverted legend) expose models that ignore the picture. Every answer is checked twice: by the graph solver and by an independent verifier that sees only the PNG and the question text (1131/1131 agree on the v2 sample). Pixel-mutation tests are tracked 176/176 (classic) and 85/85 per new style. One command, no API key, no manual fixes. A real Gemini free-tier run is included, with intervals and honest limits.

## Technology stack (377/1024 chars)

Python 3; Pillow (rendering); NumPy + SciPy ndimage (morphological pixel verifier, Hungarian assignment); Tesseract OCR via pytesseract (tag reading); pytest (unit, determinism and pixel-mutation tests); stdlib urllib model adapters for Anthropic, OpenAI-compatible and Gemini APIs (keys from env vars only); JSONL task format; CLI: generate / evaluate / report. No GPU needed.

Update the numbers once model results exist.
