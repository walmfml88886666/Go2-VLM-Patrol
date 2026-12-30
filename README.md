<div align="center">

# Go2 Intelligent Inspection Lab

**RoboBrain route review for quadruped inspection**

[![Tests](https://github.com/walmfml88886666/go2-intelligent-inspection-lab/actions/workflows/test.yml/badge.svg)](https://github.com/walmfml88886666/go2-intelligent-inspection-lab/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/walmfml88886666/go2-intelligent-inspection-lab?color=00776c)](https://github.com/walmfml88886666/go2-intelligent-inspection-lab/releases/latest)
![Platform](https://img.shields.io/badge/Python-3.10%2B-28578c)

[Quick start](#run-a-patrol) · [Model guide](docs/review.md) · [Sensor rig](docs/platform.md) · [Results](docs/evaluation.md) · [Roadmap](https://github.com/users/walmfml88886666/projects/1) · [Discussions](https://github.com/walmfml88886666/go2-intelligent-inspection-lab/discussions)

</div>

| Simulated Go2 EDU | Interactive inspection yard |
| :---: | :---: |
| ![Go2 EDU with a depth camera and XT-16](assets/go2.jpg) | ![Synthetic aisle and three inspection legs](assets/yard.png) |

A quadruped reaches a blocked aisle. Which detour gives it enough room to turn? This lab separates three decisions. Geometry rules out impassable routes. RoboBrain compares the remaining choices using a front view and route measurements. A final check can reject its preference.

**[Download the standalone route explorer](https://github.com/walmfml88886666/go2-intelligent-inspection-lab/releases/latest/download/inspection.html)** and open it locally. Scrub through a patrol, compare candidate paths and watch the queue when a station closes.

## Run a patrol

Python 3.10+ is sufficient for the portable simulation. It has no network or robot interface.

```sh
git clone https://github.com/walmfml88886666/go2-intelligent-inspection-lab.git
cd go2-intelligent-inspection-lab
python3 -m patrol boxes
python3 -m patrol.report
python3 -m patrol.replay
python3 -m patrol crossing --trace > crossing.json
python3 -m unittest discover -s tests -v
```

The report command creates `inspection.html`. Replay checks the recorded decisions without loading model weights. To use your own paired camera frames, follow the [local model setup](docs/review.md).

## Run with a simulated camera

The optional MuJoCo camera renders a view from the robot's position and heading whenever the planner has multiple choices. The frozen RoboBrain model receives this image and the measurements of the current candidates. No site photographs are required.

| Forward view at the first decision | Try it |
| --- | --- |
| ![MuJoCo view of two boxes and shelves](assets/front.jpg) | Start with the [camera setup](docs/review.md#simulated-camera). Compare your result with the [recorded run](https://github.com/walmfml88886666/go2-intelligent-inspection-lab/releases/download/v0.4.0/boxes.json). |

## What changed in simulation?

In 12 articulated simulator runs, RoboBrain changed **five** route decisions. Three selected wider corridors. Two selected slightly shorter bypasses at the same planned margin. Both review configurations reached the same 11 destinations and preserved the one sealed target.

![Candidate margins compared across three aisle configurations](assets/margins.svg)

[Inspect the experiment](docs/evaluation.md) · [Replay data](patrol/records.json) · [Compare the rule-based project](https://github.com/walmfml88886666/go2-rule-based-inspection-navigation)

## Project structure

```text
go2-intelligent-inspection-lab/
├── assets/            # Simulation images and evaluation figures
├── docs/
│   ├── evaluation.md  # Experimental setup and results
│   ├── platform.md    # Robot platform and sensor configuration
│   └── review.md      # RoboBrain route review protocol
├── patrol/
│   ├── routes.py      # Grid-based route planning
│   ├── camera.py      # Simulated camera views
│   ├── brain.py       # Multimodal model inference
│   ├── gate.py        # Route acceptance and fallback rules
│   └── replay.py      # Offline decision replay
├── tests/             # Automated tests
├── Dockerfile         # Container configuration
└── pyproject.toml     # Python package metadata
```

## Mission design

Reach both inspection stations in order and return to the starting cell. A corridor closure can change the route. It never removes a station from the queue.

| Scenario | Change in the yard | Expected result |
| --- | --- | --- |
| `clear` | Fixed shelves | Visit both stations and return |
| `boxes` | Two obstacles in the aisle | Choose a detour |
| `closure` | A partition blocks the direct path | Switch corridors |
| `crossing` | A cart enters and stays in the aisle | Replan from the current cell |
| `sealed` | The first destination is occupied | Stay put and preserve all three stops |

The portable runner searches a 0.4 m grid with four clearance penalties. Each step checks the full disk proxy along its segment. The [planner](patrol/routes.py) subtracts a sampling allowance from the measured gap. The Go2 rendering shows the separate articulated simulator. This distribution uses synthetic layouts and excludes site surveys, weights and workstation configuration.

## Route review

[Run the optional RoboBrain reviewer](docs/review.md) to compare geometrically valid routes against a matched camera frame. Inspect raw token scores and selected indices using `--trace`. Model output cannot create waypoints, change the destination or approve an occupied segment.
