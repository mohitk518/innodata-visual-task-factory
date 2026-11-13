# Technical risks and limitations (honest statement)

| Risk / limitation | Impact | Mitigation |
|---|---|---|
| Diagrams are stylised, not real P&IDs (no ISA symbol library, colour legend) | External validity | Say so plainly; greyscale robustness variant; possibly a second family |
| Pixel verifier relies on Tesseract OCR | Verification could fail on unusual fonts | Fixed font; disagreements are reported, never hidden; tags rejected if illegible |
| Pixel verifier shares conventions with renderer (same team wrote both) | Not fully independent | It uses only pixels + public legend; stress-tested on 100+ diagrams; one real bug found and fixed |
| Answer imbalance (reach mostly "yes") | Inflated scores for yes-biased models | Rebalance; report per-answer accuracy and balanced accuracy |
| Model access / limits unknown | Evaluation scope | Cache replies; small stratified sets first |
| Prior P&ID QA work (PIDQA, ChatP&ID, NeurIPS 2026 paper) | Originality score | Emphasise counterfactual twins, state-dependence, independent verification |
| Dashboard instructions unseen | Possible format mismatch | Read dashboard ASAP |
