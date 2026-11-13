# Evaluation report

task set: `samples/v1/tasks.jsonl`

## baseline-always-no

predictions: 740 · parse rate 1.0 · API errors 0 · macro accuracy **0.449**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| flow | 98 | 0.5 (0.403–0.597) | 0.5 | 0.0 |
| isolate_set | 100 | 0.34 (0.255–0.437) |  | 0.34 |
| isolated | 78 | 0.513 (0.404–0.621) | 0.5 | 0.0 |
| pair_check | 86 | 0.5 (0.397–0.603) | 0.5 | 0.0 |
| pair_state | 178 | 0.5 (0.427–0.573) | 0.5 | 0.0 |
| reach_set | 100 | 0.29 (0.21–0.385) |  | 0.29 |
| whatif | 100 | 0.5 (0.404–0.596) | 0.5 | 0.0 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 89 | 0.0 | 1.0 |
| pair_check | 43 | 0.0 | 1.0 |

by_route_crossings: 0: 0.483 (n=118), 1-2: 0.476 (n=229), 3+: 0.544 (n=193)

by_check_valves_in_plant: 0: 0.412 (n=119), 1+: 0.527 (n=421)

by_plant_size: 4-5: 0.449 (n=156), 6-7: 0.495 (n=220), 8+: 0.561 (n=164)

misreading attribution over 269 wrong yes/no answers: reverses_check_valves 57, ignores_valve_state 38, crossings_as_junctions 19

## baseline-always-yes

predictions: 740 · parse rate 1.0 · API errors 0 · macro accuracy **0.445**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| flow | 98 | 0.5 (0.403–0.597) | 0.5 | 1.0 |
| isolate_set | 100 | 0.34 (0.255–0.437) |  | 0.34 |
| isolated | 78 | 0.487 (0.379–0.596) | 0.5 | 1.0 |
| pair_check | 86 | 0.5 (0.397–0.603) | 0.5 | 1.0 |
| pair_state | 178 | 0.5 (0.427–0.573) | 0.5 | 1.0 |
| reach_set | 100 | 0.29 (0.21–0.385) |  | 0.29 |
| whatif | 100 | 0.5 (0.404–0.596) | 0.5 | 1.0 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 89 | 0.0 | 1.0 |
| pair_check | 43 | 0.0 | 1.0 |

by_route_crossings: 0: 0.517 (n=118), 1-2: 0.524 (n=229), 3+: 0.456 (n=193)

by_check_valves_in_plant: 0: 0.588 (n=119), 1+: 0.473 (n=421)

by_plant_size: 4-5: 0.551 (n=156), 6-7: 0.505 (n=220), 8+: 0.439 (n=164)

misreading attribution over 271 wrong yes/no answers: ignores_valve_state 163, crossings_as_junctions 121, ignores_check_direction 91, reverses_check_valves 77

## baseline-pixel-verifier

predictions: 740 · parse rate 1.0 · API errors 0 · macro accuracy **1.0**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| flow | 98 | 1.0 (0.962–1.0) | 1.0 | 0.5 |
| isolate_set | 100 | 1.0 (0.963–1.0) |  | 1.0 |
| isolated | 78 | 1.0 (0.953–1.0) | 1.0 | 0.487 |
| pair_check | 86 | 1.0 (0.957–1.0) | 1.0 | 0.5 |
| pair_state | 178 | 1.0 (0.979–1.0) | 1.0 | 0.5 |
| reach_set | 100 | 1.0 (0.963–1.0) |  | 1.0 |
| whatif | 100 | 1.0 (0.963–1.0) | 1.0 | 0.5 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 89 | 1.0 | 0.0 |
| pair_check | 43 | 1.0 | 0.0 |

by_route_crossings: 0: 1.0 (n=118), 1-2: 1.0 (n=229), 3+: 1.0 (n=193)

by_check_valves_in_plant: 0: 1.0 (n=119), 1+: 1.0 (n=421)

by_plant_size: 4-5: 1.0 (n=156), 6-7: 1.0 (n=220), 8+: 1.0 (n=164)

misreading attribution over 0 wrong yes/no answers: none

## baseline-random

predictions: 740 · parse rate 1.0 · API errors 0 · macro accuracy **0.445**

| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |
|---|---|---|---|---|
| flow | 98 | 0.49 (0.393–0.587) | 0.49 | 0.52 |
| isolate_set | 100 | 0.34 (0.255–0.437) |  | 0.34 |
| isolated | 78 | 0.474 (0.367–0.584) | 0.472 | 0.423 |
| pair_check | 86 | 0.547 (0.442–0.647) | 0.547 | 0.558 |
| pair_state | 178 | 0.433 (0.362–0.506) | 0.433 | 0.539 |
| reach_set | 100 | 0.29 (0.21–0.385) |  | 0.29 |
| whatif | 100 | 0.54 (0.443–0.634) | 0.54 | 0.54 |

| minimal pairs | pairs | both correct | image-insensitive |
|---|---|---|---|
| pair_state | 89 | 0.213 | 0.438 |
| pair_check | 43 | 0.256 | 0.581 |

by_route_crossings: 0: 0.559 (n=118), 1-2: 0.476 (n=229), 3+: 0.456 (n=193)

by_check_valves_in_plant: 0: 0.479 (n=119), 1+: 0.489 (n=421)

by_plant_size: 4-5: 0.532 (n=156), 6-7: 0.491 (n=220), 8+: 0.439 (n=164)

misreading attribution over 277 wrong yes/no answers: ignores_valve_state 117, crossings_as_junctions 82, reverses_check_valves 71, ignores_check_direction 53
