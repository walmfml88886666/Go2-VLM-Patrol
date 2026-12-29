<div align="center">

# Go2 Intelligent Inspection Lab

**Offline quadruped navigation with a fixed station order and explicit clearance checks**

[Run a patrol](#run-a-patrol) · [Mission design](#mission-design) · [Project board](https://github.com/users/walmfml88886666/projects/1) · [Rule-based baseline](https://github.com/walmfml88886666/go2-rule-based-inspection-navigation)

<img src="assets/go2.jpg" width="640" alt="MuJoCo rendering of the Go2 sensor rig with XT-16 and front depth camera">

</div>

## Run a patrol

Python 3.10+ is sufficient for the portable simulation. It has no network or robot interface.

```sh
git clone https://github.com/walmfml88886666/go2-intelligent-inspection-lab.git
cd go2-intelligent-inspection-lab
python3 -m patrol boxes
python3 -m patrol crossing --trace > crossing.json
python3 -m unittest discover -s tests -v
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

The portable runner searches a 0.4 m grid with four clearance penalties. Each step checks the full disk proxy along its segment. The [planner](patrol/routes.py) subtracts a sampling allowance from the measured gap. The image above shows the separate articulated simulator. This distribution uses synthetic layouts and excludes site surveys, weights and workstation configuration.

## Route review

[Run the optional RoboBrain reviewer](docs/review.md) to compare geometrically valid routes against a matched camera frame. Inspect raw token scores and selected indices using `--trace`. Model output cannot create waypoints, change the destination or approve an occupied segment.
