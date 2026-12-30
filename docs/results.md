# On-demand route selection

[Home](../README.md) · [Replay code](../patrol/compare.py) · [Recorded inputs](../patrol/focused.json)

## Two boxes

In the [portable camera run](https://github.com/walmfml88886666/Go2-VLM-Patrol/releases/download/v0.5.0/boxes.json), two alternative routes on the outbound leg exceeded the turning limit. The planner skipped the camera and the model. On the return leg it kept candidates 0 and 1. RoboBrain selected the second. Both measured 10.59 m. Planned margin increased from 4.93 cm to 7.00 cm in the disk model.

## Articulated comparison

We used the same 14 requests for one simulated Go2 in MuJoCo 4.2.0. The suite covers a hall and a synthetic depot, including five offsets in the same aisle, unseen boxes, a moving cart, a closed destination and early or late detours. Each condition ran once. The previous run is archived. The spatial prompt adds bearings one and three metres down the route. On demand retains the original prompt, filters ineligible alternatives and defers loading until the first eligible comparison.

| Outcome | Previous | Spatial prompt with filtering | On demand |
| --- | ---: | ---: | ---: |
| Reached and photographed | 13 | 13 | 13 |
| Closed station pending | 1 | 1 | 1 |
| Contacts reported | 0 | 0 | 0 |
| Missions loading the route model | 13 | 13 | 5 |
| Global / local comparisons | 11 / 3 | 5 / 2 | 5 / 2 |
| Accepted changes | 6 | 2 | 6 |
| Total scoring time (s) | 18.774 | 9.684 | 9.773 |
| Median time per comparison (s) | 1.338 | 1.415 | 1.425 |

Scoring time includes the request and reply, excluding model loading. Simulation time pauses during scoring. Shared machine load varied. The reduction comes from fewer calls. The data do not establish faster individual inference or a higher arrival rate.

| Accepted changes in the on-demand run | Gain in planned margin | Change in path length |
| --- | ---: | ---: |
| Aisle 0 | +21.48 cm | +14.78 cm |
| Aisle 1 | +10.14 cm | +16.91 cm |
| Aisle 4 | +14.09 cm | +11.61 cm |
| Boxes, global | +2.53 cm | +26.94 cm |
| Boxes and shifted boxes, local (each) | unchanged | −2.76 cm |

Run `python3 -m patrol.compare` to reproduce the shortlist, remapping and gate outcomes on the retained run. It does not reconstruct the camera frames or robot physics. The [earlier study](evaluation.md) uses a different 12-request suite and remains available through `python3 -m patrol.replay`.

## Transfer tests

Two offline adapters continued the same parent with 7,895 examples per epoch. One mixed paired Chinese closure instructions with perception, trajectories and planning. The control replaced 1,440 paired examples with resampled older condition questions. Both were trained for three epochs, with validation selecting the checkpoint. Neither runs in the public planner.

The paired model solved 20 of 48 blocked-route questions versus 1 for the control, but missed 30 of 192 required rejections across four Chinese tasks, versus 7 for the control. On a separate [NaviTrace](https://huggingface.co/datasets/leggedrobotics/navitrace) validation subset, the paired model predicted the correct horizontal third of the legged robot's destination in 204 of 450 images. The same instructions with gray images yielded 263 correct. This derived task excludes ambiguous endpoints and is distinct from the official trajectory benchmark. We retain the frozen route model.

The research data include [Penn-Fudan](https://www.cis.upenn.edu/~jshi/ped_html/), [LOCO](https://github.com/tum-fml/loco), [COCO](https://cocodataset.org/), [TraCon](https://github.com/ikatsamenis/Cone-Detection), [ETH/UCY trajectories](https://github.com/abduallahmohamed/Social-STGCNN), robot camera frames and map-derived candidates. No source imagery, private maps or trained weights are distributed here.
