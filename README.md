<div align="center">

![Go2 VLM Patrol — an instrumented quadruped takes a detour around crates](assets/patrol.svg)

**基于视觉语言大模型的机器狗智能巡检**

[![Tests](https://github.com/walmfml88886666/Go2-VLM-Patrol/actions/workflows/test.yml/badge.svg)](https://github.com/walmfml88886666/Go2-VLM-Patrol/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/walmfml88886666/Go2-VLM-Patrol?color=00776c)](https://github.com/walmfml88886666/Go2-VLM-Patrol/releases/latest)
![Python 3.10 or newer](https://img.shields.io/badge/Python-3.10%2B-28578c)

[中文指南](docs/zh.md) · [Quick start](#quick-start) · [Camera setup](docs/review.md#simulated-camera) · [Experiments](docs/results.md) · [Sensor rig](docs/platform.md) · [Discussions](https://github.com/walmfml88886666/Go2-VLM-Patrol/discussions)

</div>

A delivery cart blocks the aisle. Can a quadruped still reach the next station? **Go2 VLM Patrol** searches for a detour, keeps the station queue intact and asks RoboBrain to compare routes only when its answer can change the plan.

[**Open the route explorer offline ↓**](https://github.com/walmfml88886666/Go2-VLM-Patrol/releases/latest/download/inspection.html)  Download the HTML file and open it in a browser. Choose **Crossing** to follow a replan or **Sealed** to see why the robot waits.

## Quick start

The planner and recorded experiments run with Python 3.10+ and the standard library. No model download, network service or robot connection is required after cloning.

```sh
git clone https://github.com/walmfml88886666/Go2-VLM-Patrol.git
cd Go2-VLM-Patrol
python3 -m patrol crossing
python3 -m patrol.report
python3 -m patrol.compare
```

Open `inspection.html` to explore all five layouts. The last command replays the recorded route decisions from 14 articulated simulations. Expect **7 model calls** and **6 accepted changes**.

## How a route gets chosen

1. **Plan.** Search the map for paths to the current station. Reject blocked segments and check the robot footprint.
2. **Compare on demand.** Remove alternatives that cannot pass the existing limits. If a choice remains, a local RoboBrain2.5-4B model can rank it using a forward view, clearance, distance, turn and initial heading.
3. **Execute.** Map the answer back to the original route. A weak, late or invalid reply keeps the geometric choice. A closed goal stays in the queue.

[Run with a simulated camera](docs/review.md) · [Inspect the decision code](patrol/review.py) · [Read a recorded example](docs/results.md#two-boxes)

## Results

![Model loads fell from 13 to 5 missions. Seven comparisons replaced fourteen while retaining six route changes.](assets/decisions.svg)

In the articulated MuJoCo study, both configurations reached and photographed **13 of 14** destinations, kept one closed station pending and recorded no simulated contacts. The six changes matched across configurations. Four increased planned clearance and two shortened local detours. Each condition ran once.

[Protocol and limitations](docs/results.md) · [Decision records](patrol/focused.json) · [Earlier 12-run study](docs/evaluation.md)

## Explore the scenarios

| Run with `python3 -m patrol` | What to watch |
| --- | --- |
| `clear` | Visit two stations and return home. |
| `boxes` | Compare a short aisle with alternatives around two obstacles. |
| `closure` | A partition forces a different corridor. |
| `crossing` | A cart enters the route and stays there. |
| `sealed` | The first station is blocked. All three stops remain pending. |

The portable runner uses a disk on a synthetic 0.4 m grid. The optional MuJoCo camera renders the scene. Full-body simulation, site maps, model weights and physical control are outside this distribution.

## Project structure

```text
Go2-VLM-Patrol/
├── assets/            # Simulation images and evaluation figures
├── docs/
│   ├── results.md     # On-demand model comparison
│   ├── evaluation.md  # Experimental setup and results
│   ├── platform.md    # Robot platform and sensor configuration
│   └── review.md      # RoboBrain route review protocol
├── patrol/
│   ├── routes.py      # Grid-based route planning
│   ├── camera.py      # Simulated camera views
│   ├── brain.py       # Multimodal model inference
│   ├── focus.py       # Shortlist eligible alternatives
│   ├── compare.py     # Replay on-demand decisions
│   ├── gate.py        # Route acceptance and fallback rules
│   └── replay.py      # Offline decision replay
├── tests/             # Automated tests
├── Dockerfile         # Container configuration
└── pyproject.toml     # Python package metadata
```

## Reproduce and contribute

```sh
python3 -m patrol boxes --trace > trace.json
python3 -m patrol.replay
python3 -m unittest discover -s tests -v
```

[Roadmap](https://github.com/users/walmfml88886666/projects/1) · [Rule-based companion](https://github.com/walmfml88886666/go2-rule-based-inspection-navigation) · [RoboBrain technical report](https://arxiv.org/abs/2601.14352)
