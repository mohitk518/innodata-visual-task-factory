# Voice-over script for results/demo_video.mp4 (the video has no sound; Mohit records the voice)

Video length 3:27, 1920x1080, 30 fps. Real commands and files, no typing simulation. Two long waits (diagram generation, mutation test) are sped up 6x and labelled on screen; title cards are plain text from the repo. Times come from the actual recording (v3, terminal font 34 px). Do not say where it was recorded. Do not claim anything on the pending list. Read in your own words if you prefer.

| Time | On screen | Say |
|---|---|---|
| 0:00-0:09 | Title card: three domains, answers re-derived from pixels, what is new | IsoFactory is a visual task factory for isolation reasoning on diagrams. Three domains, and every answer is re-derived from the pixels. What is new: legend-flip twins, mutation tests, and two independent checkers. |
| 0:09-0:31 | README, scrolling slowly (zoomed) | The README answers three things: what it is, what is new, and how right it is. One command, no API key. |
| 0:31-0:36 | Title card: Working | Working implementation. |
| 0:36-0:59 | Terminal: git log, generate one diagram (the wait is shown at 6x) | This is the real repository. I generate a new diagram with a fixed seed. Each question is checked by an independent pixel verifier that sees only the picture and the question. |
| 0:59-1:03 | Title card: Variation | Meaningful variation. |
| 1:03-1:13 | Twin images side by side | Same question, one valve changed, and the verified answer flips. In a legend-flip twin the image is identical and only the legend is inverted. |
| 1:13-1:18 | Title card: Accuracy | Accuracy and validation. The unseen seed was run once. |
| 1:18-1:34 | Terminal: mutation test (wait shown at 6x) | Mutation test: edit the drawing, and the checker must follow the edit. A small run here. The full runs in the README: 176 P&ID, 2792 single-line, 1260 ladder, all followed. |
| 1:34-1:57 | Terminal: checker B figure on the unseen seed, ladder model report | On a new seed, run once, the second checker agrees on 1053 of 1054 tasks and the main checker on 1051 of 1054. The misses are tag-reading errors. Below, a real small-model run on the ladder domain: 0.444, which is chance. Both checkers share one author and the public legend. |
| 1:57-2:02 | Title card: real model run | A real model run, saved results only. |
| 2:02-2:25 | Browser: Gemini report | Every reply is here with prompt, raw answer, expected answer and verdict. Macro accuracy 0.407, blind 0.472: one small model, one run. Fields the run did not save say not recorded. |
| 2:25-2:29 | Title card: Robustness | Robustness to scan-like damage. |
| 2:29-2:44 | Browser: robustness table | Scan-like damage hurts. The optional robust mode helps on blur and noise, is slightly worse on small rotation, and is mixed on a full scan. |
| 2:44-2:49 | Title card: Clarity and impact | Clarity and impact. |
| 2:49-2:58 | Deck slide 2 | The deck in one slide: what it is, what is new, how right it is. |
| 2:58-3:04 | Deck appendix H | The saved Gemini results, plus the ladder and single-line runs, near chance. |
| 3:04-3:11 | Deck: robustness table | Robustness table with the sample damage. |
| 3:11-3:17 | Deck: why it is new | What is different from the earlier work we could read. Use: evaluating models on isolation drawings. Not a safety tool. |
| 3:17-3:27 | Title card: still pending | Pending: the human check of 28 tasks, a second model size, and real scans. Synthetic drawings only. |
