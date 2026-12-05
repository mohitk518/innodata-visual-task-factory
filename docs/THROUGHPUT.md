# Throughput and cost (measured 2026-12-05, 2 CPU cores, no GPU, no network calls)

| Run (command) | Result | Time |
|---|---|---|
| `python -m isofactory generate --out D --n 20 --seed 5 --profile v2 --no-verify` | 202 tasks on 53 images | 1.4 s idle (about 8,600 tasks per minute); 1.5 s, 1.7 s and 2.2 s on later runs, the last while a checker job used both cores |
| `python -m isofactory generate --out D --n 10 --seed 5 --profile v2` (adds the independent pixel verification of every task) | 112 tasks on 28 images, 112 agree, 0 disagreements | 96.9 s (about 70 tasks per minute) |

Cost: generating and verifying use no API and no paid service, only CPU time. A model evaluation costs whatever the provider charges; the one saved Gemini run used the free tier and its token cost was not recorded, so no figure is given here. Times vary with the machine; these are single runs, not averages.
