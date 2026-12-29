# Route selection in the articulated simulator

**Question.** Can a forward camera and a small set of route measurements change which verified path a quadruped follows?

## Protocol

One Go2 model ran in MuJoCo 4.2.0 with simulated depth and virtual XT-16 scans. Both configurations used the same 12 mission requests, once per condition. Seven requests cover a clear hall, two boxes, displaced boxes, a declared closure, a moving cart, a depot crate and a blocked destination. The two-box layout approximates a screenshot. Five additional runs vary the lateral centre of a single closed rectangle over 1 m in 0.25 m increments. These are five variations of one aisle.

The first reviewer used metres and radians and could score a single option. The revised prompt uses centimetres for clearance, degrees for turns, a left or right heading label and an explicit clearance priority. It skips single-option reviews. We reused frozen [RoboBrain2.5-4B](https://huggingface.co/BAAI/RoboBrain2.5-4B) weights for ranking. G2 is a separate box detector adapter. No additional training was performed for this comparison.

| Metric | Initial review | Revised review |
| --- | ---: | ---: |
| Mission runs | 12 | 12 |
| Arrived and photographed | 11 | 11 |
| Closed goal retained | 1 | 1 |
| Reported contacts | 0 | 0 |
| Scored decisions | 12 | 11 |
| Accepted changes | 0 | 5 |
| Baseline confirmed | 4 | 2 |
| Abstentions or weak scores | 5 | 0 |
| Preferences rejected by constraints | 3 | 4 |

The 11 revised decisions took 1.15–1.32 s each (median 1.24 s) from sending a prepared image to receiving a reply, excluding model startup. This workstation used GPU inference with CPU offload. The simulation clock paused at these planning boundaries. The moving cart and depot case had no eligible comparison in this run. A moving track bypasses ranking.

## Accepted changes

| Case | Scope | Geometric margin | Selected margin | Change in length |
| --- | --- | ---: | ---: | ---: |
| Aisle 0 | Global | 42.0 cm | 63.5 cm | +14.8 cm |
| Aisle 1 | Global | 42.1 cm | 52.3 cm | +16.9 cm |
| Aisle 4 | Global | 42.0 cm | 56.1 cm | +11.6 cm |
| Boxes | Local | 16.6 cm | 16.6 cm | −2.8 cm |
| Displaced boxes | Local | 16.6 cm | 16.6 cm | −2.8 cm |

Margins are planned swept-body estimates at a decision point. They do not measure the closest physical approach during execution. On the two-box global decision the model preferred a longer route with more turning and the same margin. The guard rejected it. The local choice later passed. The two similar box runs produced the same local decision.

These are development runs on reused layouts. The prompt and invocation rules changed together. The evidence establishes route changes and shows no increase in arrival count. Isolating the value of camera pixels would require a matched image ablation. Performance on new sites and physical robots remains unmeasured.

Run `python3 -m patrol.replay` to apply the gate to [the recorded inputs](../patrol/records.json). Each row is [distance in m, swept margin in m, cumulative turn in rad, initial direction in rad]. The prompt converts units at inference time. Replaying these records needs no site files.
