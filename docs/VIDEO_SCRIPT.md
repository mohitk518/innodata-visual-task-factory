# Demo video script (3 to 4 minutes, for Mohit to record)

Screen-record a terminal and a browser. Commands are real; the output shown is what the repo produces. Do not claim anything on the "Not done" list.

| Time | Show | Say (short) | Jury criterion |
|---|---|---|---|
| 0:00-0:20 | README first screen | "IsoFactory draws piping, single-line and ladder diagrams, asks isolation questions, and checks every answer from the pixels." Point at the "What is new" block. | Clarity |
| 0:20-1:10 | Terminal: `git clone https://github.com/mohitk518/innodata-visual-task-factory && cd innodata-visual-task-factory`, `pip install -r requirements.txt`, `sh scripts/demo.sh` (about 2 min, speed up the wait) | "One command, no API key: generate, pixel-verify, baselines, report." Show the final lines. | Working |
| 1:10-1:50 | Open docs/img/example_plant.png and example_twin.png side by side | "Flip one valve, the answer flips. Legend-flip twin: identical image, inverted legend." | Meaningful variation, Originality |
| 1:50-2:30 | docs/VALIDATION.md "Both domains at a glance" and README "Validation at a glance" table | "Independent pixel checker agrees on every stored answer; second checker 1270 of 1270 and 1604 of 1621 on fresh plants; mutation tests follow single-symbol edits." Say honestly: same author, public legend. | Accuracy and validation |
| 2:30-3:00 | Open results/gemini_report.html in a browser, scroll one wrong example (prompt, raw reply, expected answer) | "A real small-model run: macro 0.407, blind 0.472. One model, small run. Fields not saved say not recorded." | Accuracy, Impact |
| 3:00-3:20 | docs/img/example_degraded.png and robustness table in docs/VALIDATION.md | "Scan-like damage hurts; the optional robust mode helps on blur and noise, slightly worse on small rotation." | Variation, honesty |
| 3:20-3:50 | README Pending line, docs/USE_CASES.md | "Use: screening models and practice on isolation reading. Not a safety tool. Pending: human check, more models." | Impact, Clarity |

Video is already recorded: results/demo_video.mp4 (silent; Mohit adds the voice from docs/VOICEOVER.md).

Checklist before recording: run the demo once beforehand; close other windows; no API key on screen; do not open the Participant Dashboard form.
