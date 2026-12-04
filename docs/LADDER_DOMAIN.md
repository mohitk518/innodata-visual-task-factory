# Third domain: relay ladder logic

Why: the first two domains (P&ID, single-line) are about **paths**. Ladder logic is about **Boolean evaluation**: contacts are normally open or normally closed, in series (AND) or in parallel branches (OR), and a contact can depend on the state of a coil from a rung above. The same factory idea (seeded generator, independent pixel checker, twins, mutation test) applies to a different kind of reasoning.

## What is drawn
Two power rails; each rung is a conductor with contacts and ends in a coil (orange circle, `Yn`). A contact is a pair of blue bars; a **diagonal slash** marks the type. A small square above a contact gives its input (green ON, red OFF); a contact named like a coil has no square and follows that coil. Series contacts are AND; branches that split and rejoin (black dots) are OR.

**What the legend decides:** standard legend, slash = normally closed; flipped legend, slash = normally open. The flipped legend is the legend-flip twin: byte-identical image, different answers.

## Question families (90 tasks in `samples/ladder`)
| Family | Question | Answer |
|---|---|---|
| energized | With every input as shown, is coil Yn energized? | yes/no |
| whatif | If input Xn is switched, is coil Yn energized? | yes/no |
| flipset | List every input that, switched alone, changes whether Yn is energized | set |
| pair_state | one input square flipped, answer flips (scored as a pair) | yes/no x2 |
| pair_legend | same image, opposite legend (scored as a pair) | yes/no x2 |

## Independent checker (`verify_ladder.py`)
Sees only the PNG, the question text and the public legend. Colour masks give contacts (blue bar pairs), input squares and coils (orange rings); nets are connected components of the black conductor mask; contact terminals are found by probing along the rung; tags by OCR; the Boolean evaluation is re-implemented, not imported from the solver. It never reads the plant or the stored answer.

## Results
See `docs/VALIDATION.md`: 90 / 90 tasks; mutation 1260 / 1260 (192 changed the answer). Mutations: repaint an input's squares, erase or add a slash, paint a wire across a contact, erase the wire in front of or behind a coil.

## Limits
Small (10 plants, 90 tasks), clean renders, one drawing style, no model run on this domain, no seal-in loops (contacts only refer to coils from rungs above, so no feedback), and the checker is by the same author as the generator and shares the public legend. It is a proof that the factory transfers, not a finished benchmark.
