# Voice-over script for results/demo_video.mp4 (the video has no sound; Mohit records the voice)

Video length 4:06, 1920x1080, 30 fps, recorded from real commands and real files (no typing simulation, no edits). Times below come from the actual recording. Do not say where it was recorded. Do not claim anything on the pending list (human check of 28 tasks, more than one model size, real scans). Read in your own words if you prefer.

| Time | On screen | Say |
|---|---|---|
| 0:02-0:37 | README: what it is, what is new, quickstart (page scrolls slowly) | IsoFactory is a visual task factory. It draws piping, single-line and relay-ladder diagrams, asks isolation questions, and checks every answer from the pixels. What is new: legend-flip twins, mutation-tested checkers, and two independent checkers. One command, no API key. |
| 0:37-1:20 | Terminal: git log, then generate (about 25 s, output appears at the end) | This is the real repository. I generate two new diagrams with a fixed seed. Every question is checked by an independent pixel verifier that sees only the picture and the question. Output: per-family agreement, and an empty list of disagreements. |
| 1:20-1:34 | Twin images side by side | Same question, one valve changed, the verified answer flips from yes to no. In a legend-flip twin the image is identical and only the legend is inverted. |
| 1:34-2:14 | Terminal: mutation test | Mutation test: edit pixels in the drawing, and the checker must follow the edit. Here a small run, no failures. The full runs are in the README: 176 for P&ID, 2792 single-line, 1260 ladder, all followed. |
| 2:14-2:38 | Terminal: checker B figure, ladder model report | A second, separately written checker agrees on 1604 of 1621 tasks on fresh diagrams, not 100 percent, and all misses are its own. Below: a real small-model run on the ladder domain, 0.444, which is chance. Both checkers share one author and the public legend. |
| 2:38-3:08 | Browser: Gemini report, saved results only | Every reply of the real run is here with prompt, raw answer, expected answer and verdict. Macro accuracy 0.407, blind 0.472: one small model, one run. Fields the run did not save say not recorded. |
| 3:08-3:28 | Browser: robustness table | Scan-like damage hurts. The optional robust mode helps on blur and noise, is slightly worse on small rotation, and is mixed on a full scan. |
| 3:28-3:38 | Deck slide 2 | The deck summary: what it is, what is new, how right it is. |
| 3:38-3:47 | Deck appendix H | The saved Gemini results, plus ladder and single-line runs near chance. |
| 3:47-3:55 | Deck appendix G | Robustness table with the sample damage. |
| 3:55-4:03 | Deck appendix F | What is different from the earlier work we could read. Pending: human check of 28 tasks, more models, real scans. Not a safety tool. |
