# Evaluation report

task set: `results/v2/subset20/tasks.jsonl`

## gemini_gemini-3.5-flash-lite

predictions: 238 · parse rate 1.0 · API errors 0 · macro accuracy **0.407**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| double_block | 14 | 0.571 (0.326–0.786) | 0.521 | 0.143 |
| flow | 20 | 0.55 (0.342–0.742) | 0.55 | 0.15 |
| isolate_ops | 8 | 0.0 (0.0–0.324) |  | 0.0 |
| isolate_set | 20 | 0.15 (0.052–0.36) |  | 0.278 |
| isolated | 20 | 0.6 (0.387–0.781) | 0.6 | 0.9 |
| pair_check | 20 | 0.45 (0.258–0.658) | 0.45 | 0.15 |
| pair_dbb | 22 | 0.5 (0.307–0.693) | 0.5 | 0.182 |
| pair_legend | 36 | 0.472 (0.32–0.63) | 0.472 | 0.139 |
| pair_state | 40 | 0.475 (0.329–0.625) | 0.475 | 0.075 |
| reach_set | 20 | 0.15 (0.052–0.36) |  | 0.31 |
| whatif | 18 | 0.556 (0.337–0.754) | 0.556 | 0.611 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 20 | 0.0 | 0.95 |
| pair_check | 10 | 0.0 | 0.9 |
| pair_dbb | 11 | 0.0 | 1.0 |
| pair_legend | 18 | 0.0 | 0.944 |

by_route_crossings: 0: 0.507 (n=75), 1-2: 0.49 (n=49), 3+: 0.53 (n=66)

by_check_valves_in_plant: 0: 0.472 (n=36), 1+: 0.519 (n=154)

by_plant_size: 4-5: 0.449 (n=69), 6-7: 0.545 (n=66), 8+: 0.545 (n=55)

misreading attribution over 93 wrong yes/no answers: reverses_check_valves 19, ignores_flipped_legend 13, ignores_valve_state 9, ignores_check_direction 2, crossings_as_junctions 2

## gemini_gemini-3.5-flash-lite-blind

predictions: 238 · parse rate 0.992 · API errors 0 · macro accuracy **0.472**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| double_block | 14 | 0.571 (0.326–0.786) | 0.5 | 0.0 |
| flow | 20 | 0.5 (0.299–0.701) | 0.5 | 0.0 |
| isolate_ops | 8 | 0.625 (0.306–0.863) |  | 0.625 |
| isolate_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| isolated | 20 | 0.4 (0.219–0.613) | 0.4 | 0.0 |
| pair_check | 20 | 0.5 (0.299–0.701) | 0.5 | 0.0 |
| pair_dbb | 22 | 0.5 (0.307–0.693) | 0.5 | 0.0 |
| pair_legend | 36 | 0.5 (0.345–0.655) | 0.5 | 0.0 |
| pair_state | 40 | 0.5 (0.352–0.648) | 0.5 | 0.0 |
| reach_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| whatif | 18 | 0.5 (0.29–0.71) | 0.5 | 0.0 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 20 | 0.0 | 1.0 |
| pair_check | 10 | 0.0 | 1.0 |
| pair_dbb | 11 | 0.0 | 1.0 |
| pair_legend | 18 | 0.0 | 1.0 |

by_route_crossings: 0: 0.493 (n=75), 1-2: 0.429 (n=49), 3+: 0.545 (n=66)

by_check_valves_in_plant: 0: 0.472 (n=36), 1+: 0.5 (n=154)

by_plant_size: 4-5: 0.464 (n=69), 6-7: 0.485 (n=66), 8+: 0.545 (n=55)

misreading attribution over 94 wrong yes/no answers: reverses_check_valves 18, ignores_valve_state 10, ignores_flipped_legend 10, crossings_as_junctions 5

## gemini_gemini-3.5-flash-lite-base-random

predictions: 238 · parse rate 1.0 · API errors 0 · macro accuracy **0.483**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| double_block | 14 | 0.429 (0.214–0.674) | 0.438 | 0.571 |
| flow | 20 | 0.65 (0.433–0.819) | 0.65 | 0.35 |
| isolate_ops | 8 | 0.625 (0.306–0.863) |  | 0.625 |
| isolate_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| isolated | 20 | 0.55 (0.342–0.742) | 0.55 | 0.55 |
| pair_check | 20 | 0.5 (0.299–0.701) | 0.5 | 0.7 |
| pair_dbb | 22 | 0.545 (0.347–0.731) | 0.545 | 0.5 |
| pair_legend | 36 | 0.417 (0.271–0.578) | 0.417 | 0.583 |
| pair_state | 40 | 0.55 (0.398–0.693) | 0.55 | 0.55 |
| reach_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| whatif | 18 | 0.444 (0.246–0.663) | 0.444 | 0.389 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 20 | 0.25 | 0.6 |
| pair_check | 10 | 0.1 | 0.8 |
| pair_dbb | 11 | 0.182 | 0.727 |
| pair_legend | 18 | 0.222 | 0.389 |

by_route_crossings: 0: 0.547 (n=75), 1-2: 0.449 (n=49), 3+: 0.515 (n=66)

by_check_valves_in_plant: 0: 0.667 (n=36), 1+: 0.474 (n=154)

by_plant_size: 4-5: 0.522 (n=69), 6-7: 0.485 (n=66), 8+: 0.527 (n=55)

misreading attribution over 93 wrong yes/no answers: ignores_valve_state 26, reverses_check_valves 16, crossings_as_junctions 12, ignores_flipped_legend 9, ignores_check_direction 9

## gemini_gemini-3.5-flash-lite-base-always-yes

predictions: 238 · parse rate 1.0 · API errors 0 · macro accuracy **0.469**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| double_block | 14 | 0.429 (0.214–0.674) | 0.5 | 1.0 |
| flow | 20 | 0.5 (0.299–0.701) | 0.5 | 1.0 |
| isolate_ops | 8 | 0.625 (0.306–0.863) |  | 0.625 |
| isolate_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| isolated | 20 | 0.5 (0.299–0.701) | 0.5 | 1.0 |
| pair_check | 20 | 0.5 (0.299–0.701) | 0.5 | 1.0 |
| pair_dbb | 22 | 0.5 (0.307–0.693) | 0.5 | 1.0 |
| pair_legend | 36 | 0.5 (0.345–0.655) | 0.5 | 1.0 |
| pair_state | 40 | 0.5 (0.352–0.648) | 0.5 | 1.0 |
| reach_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| whatif | 18 | 0.5 (0.29–0.71) | 0.5 | 1.0 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 20 | 0.0 | 1.0 |
| pair_check | 10 | 0.0 | 1.0 |
| pair_dbb | 11 | 0.0 | 1.0 |
| pair_legend | 18 | 0.0 | 1.0 |

by_route_crossings: 0: 0.507 (n=75), 1-2: 0.551 (n=49), 3+: 0.439 (n=66)

by_check_valves_in_plant: 0: 0.528 (n=36), 1+: 0.487 (n=154)

by_plant_size: 4-5: 0.522 (n=69), 6-7: 0.5 (n=66), 8+: 0.455 (n=55)

misreading attribution over 96 wrong yes/no answers: ignores_valve_state 44, crossings_as_junctions 22, ignores_check_direction 16, reverses_check_valves 15, ignores_flipped_legend 8

## gemini_gemini-3.5-flash-lite-base-always-no

predictions: 238 · parse rate 1.0 · API errors 0 · macro accuracy **0.481**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| double_block | 14 | 0.571 (0.326–0.786) | 0.5 | 0.0 |
| flow | 20 | 0.5 (0.299–0.701) | 0.5 | 0.0 |
| isolate_ops | 8 | 0.625 (0.306–0.863) |  | 0.625 |
| isolate_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| isolated | 20 | 0.5 (0.299–0.701) | 0.5 | 0.0 |
| pair_check | 20 | 0.5 (0.299–0.701) | 0.5 | 0.0 |
| pair_dbb | 22 | 0.5 (0.307–0.693) | 0.5 | 0.0 |
| pair_legend | 36 | 0.5 (0.345–0.655) | 0.5 | 0.0 |
| pair_state | 40 | 0.5 (0.352–0.648) | 0.5 | 0.0 |
| reach_set | 20 | 0.3 (0.145–0.519) |  | 0.3 |
| whatif | 18 | 0.5 (0.29–0.71) | 0.5 | 0.0 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 20 | 0.0 | 1.0 |
| pair_check | 10 | 0.0 | 1.0 |
| pair_dbb | 11 | 0.0 | 1.0 |
| pair_legend | 18 | 0.0 | 1.0 |

by_route_crossings: 0: 0.493 (n=75), 1-2: 0.449 (n=49), 3+: 0.561 (n=66)

by_check_valves_in_plant: 0: 0.472 (n=36), 1+: 0.513 (n=154)

by_plant_size: 4-5: 0.478 (n=69), 6-7: 0.5 (n=66), 8+: 0.545 (n=55)

misreading attribution over 94 wrong yes/no answers: reverses_check_valves 18, ignores_valve_state 10, ignores_flipped_legend 10, crossings_as_junctions 5
