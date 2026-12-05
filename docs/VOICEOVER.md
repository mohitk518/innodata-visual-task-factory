# Voice-over script for results/demo_video.mp4 (the video has no sound; Mohit records the voice)

Video length 3:43, 1920x1080, 30 fps. Real commands and files, no typing simulation. Three long waits (diagram generation, mutation test, verified throughput run) are sped up 6x and labelled on screen; title cards are plain text from the repo. Times come from the actual recording (v5, terminal font 34 px). Do not say where it was recorded. Do not claim anything on the pending list. Read in your own words if you prefer.

| Time | On screen | Say |
|---|---|---|
| 0:00-0:09 | Title card | IsoFactory is a visual task factory for isolation reasoning on diagrams. Three domains, every answer re-derived from the pixels. What is new: legend-flip twins, mutation tests, two independent checkers. |
| 0:09-0:18 | README, zoomed, scrolling | The README says what it is, what is new and how right it is. One command, no API key. |
| 0:18-0:22 | Card: Working | Working implementation. |
| 0:22-0:43 | Terminal: git log, generate one diagram (wait at 6x) | The real repository. A new diagram with a fixed seed, and each question checked by an independent pixel verifier. |
| 0:43-0:58 | Terminal: CI log lines | The continuous-integration log: the Docker image builds, the key-free run works with the network off, and 57 tests pass. This is a log, not a live Docker run in this video. |
| 0:58-1:04 | Card: Variation | Meaningful variation: three domains, and twins. |
| 1:04-1:15 | Three domains side by side | Three domains: piping, electrical single-line, relay ladder. One real task each, with the answer the pixel checker confirmed: no, yes, yes. |
| 1:15-1:24 | Twin images | One valve changed and the answer flips; in a legend-flip twin the image is identical and only the legend is inverted. |
| 1:24-1:30 | Card: Accuracy | Accuracy and validation. Unseen seeds were run once. |
| 1:30-1:46 | Terminal: mutation test (wait at 6x) | Edit the drawing and the checker must follow. The full runs: 176, 2792 and 1260 checks, all followed. |
| 1:46-1:57 | Validation page, checker A section | Checker A misread some tags. I fixed that on one tuning seed only, then ran a new seed once: 1076 of 1076 tasks, all 272 tag sets right. One run, one generator, same author. |
| 1:57-2:04 | Card: Originality | Originality and engineering. Two checkers written separately. |
| 2:04-2:19 | Terminal: verify_b.py header | Checker B uses template matching on its own nets and shares only the public legend. Tag reading votes over OCR variants. |
| 2:19-2:27 | Deck: why it is new | What is different from the earlier work I could read. Not seen is not proven absent. |
| 2:27-2:34 | Card: Impact | Practical impact. |
| 2:34-3:01 | Terminal: two timed runs (second at 6x) | Generating 202 tasks takes one to two seconds on two CPU cores; with independent verification about 70 tasks a minute. |
| 3:01-3:05 | THROUGHPUT page | No API and no paid service. The cost of a model run is not recorded here. |
| 3:05-3:10 | Card: real model run | A real model run, saved results only. |
| 3:10-3:17 | Gemini report | Every reply with prompt, raw answer, expected answer. Macro accuracy 0.407, blind 0.472, one small model, one run. |
| 3:17-3:32 | Card, robustness table | Scan-like damage hurts. The robust mode helps on blur and noise, mixed on a full scan. |
| 3:32-3:35 | Deck slide 2 | The deck in one slide. |
| 3:35-3:43 | Card: pending | Pending: the human check of 28 tasks, a second model size, real scans. Synthetic drawings only. |
