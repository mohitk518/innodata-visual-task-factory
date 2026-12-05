# Voice-over script for results/demo_video.mp4 (the video has no sound; Mohit records the voice)

Video length 4:22, 1920x1080, 30 fps. Real commands and files, no typing simulation. Two long waits (diagram generation, mutation test) are sped up 6x and labelled on screen; title cards are plain text from the repo. Times come from the actual recording. Do not say where it was recorded. Do not claim anything on the pending list. Read in your own words if you prefer.

| Time | On screen | Say |
|---|---|---|
| 0:00-0:07 | Title card: three domains, answers re-derived from pixels, what is new | IsoFactory is a visual task factory for isolation reasoning on diagrams. Three domains, and every answer is re-derived from the pixels. What is new: legend-flip twins, mutation tests, and two independent checkers. |
| 0:07-0:45 | README, scrolling slowly (zoomed) | The README answers three things: what it is, what is new, and how right it is, with a real quickstart. One command, no API key. |
| 0:45-0:51 | Title card: Working | Working implementation. |
| 0:51-1:15 | Terminal: git log, generate one diagram (the wait is shown at 6x) | This is the real repository. I generate a new diagram with a fixed seed. Each question is checked by an independent pixel verifier that sees only the picture and the question. The result: per-family agreement and an empty list of disagreements. |
| 1:15-1:21 | Title card: Variation | Meaningful variation. |
| 1:21-1:35 | Twin images side by side | Same question, one valve changed, and the verified answer flips from yes to no. In a legend-flip twin the image is identical and only the legend is inverted. |
| 1:35-1:41 | Title card: Accuracy | Accuracy and validation. |
| 1:41-2:00 | Terminal: mutation test (wait shown at 6x) | Mutation test: edit the drawing, and the checker must follow the edit. A small run here, with no failures. The full runs in the README: 176 P&ID, 2792 single-line, 1260 ladder, all followed. |
| 2:00-2:23 | Terminal: checker B figure, ladder model report | A second, separately written checker agrees on 1604 of 1621 tasks on fresh diagrams. That is not 100 percent, and all misses are its own. Below, a real small-model run on the ladder domain: 0.444, which is chance. Both checkers share one author and the public legend. |
| 2:23-2:29 | Title card: real model run | A real model run, saved results only. |
| 2:29-3:01 | Browser: Gemini report | Every reply is here with prompt, raw answer, expected answer and verdict. Macro accuracy 0.407, blind 0.472: one small model, one run. Fields the run did not save say not recorded. |
| 3:01-3:07 | Title card: Robustness | Robustness to scan-like damage. |
| 3:07-3:29 | Browser: robustness table | Scan-like damage hurts. The optional robust mode helps on blur and noise, is slightly worse on small rotation, and is mixed on a full scan. |
| 3:29-3:35 | Title card: Clarity and impact | Clarity and impact. |
| 3:35-3:46 | Deck slide 2 | The deck in one slide: what it is, what is new, how right it is. |
| 3:46-3:55 | Deck: saved Gemini results | The saved Gemini results, plus the ladder and single-line runs, near chance. |
| 3:55-4:03 | Deck: robustness table | Robustness table with the sample damage. |
| 4:03-4:11 | Deck: why it is new | What is different from the earlier work we could read. Use: evaluating models on isolation drawings. Not a safety tool. |
| 4:11-4:19 | Title card: still pending | Pending: the human check of 28 tasks, a second model size, and real scans. Synthetic drawings only. |
