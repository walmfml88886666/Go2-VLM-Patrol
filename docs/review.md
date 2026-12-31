# Inside a route decision

1. Generate paths to the same station. Reject occupied segments before inference.
2. Apply the geometric comparison limits in step 4 before inference. If only the baseline survives, record `geometry` and skip loading the model. Otherwise pair the forward camera frame with up to four candidates. For each, report the swept margin in centimetres, distance in metres, cumulative turn and initial heading in degrees.
3. [RoboBrain2.5-4B](https://huggingface.co/BAAI/RoboBrain2.5-4B) scores the first answer token. A through D address the filtered list. In portable traces, `keep` maps each letter to its zero-based index in `rows`, and `selected` uses the original index. X declines the choice. Scores are full-vocabulary token probabilities, not calibrated collision probabilities.
4. [The gate](../patrol/gate.py) retains the geometric choice on a stale request, invalid score, abstention, score below 0.55 or elapsed inference above 2.5 seconds. Alternatives must preserve the baseline margin, stay within 12% of its length and add at most 0.65 radians of turning. The baseline also wins if an alternative provides no margin gain and cannot improve either length or turn.
5. Recheck the selected path. Stop on a failed check. A blocked station remains at the head of the queue.

## Decision outcomes

The [decision gate](../patrol/gate.py) reports one of the following outcomes for each evaluated route preference.

| Status | Meaning | Selected route |
| --- | --- | --- |
| `confirmed` | The model agrees with the geometric planner. | Baseline |
| `changed` | The model selects an alternative that passes all acceptance checks. | Alternative |
| `abstain` | The model declines the choice or its score falls below the acceptance threshold. | Baseline |
| `dominated` | The alternative offers no meaningful margin gain and improves neither distance nor turning. | Baseline |
| `guard` | The alternative violates a clearance, distance or turning constraint. | Baseline |
| `invalid` | The request or response fails validation. | Baseline |
| `timeout` | The elapsed inference time falls outside the allowed window. | Baseline |

Run `python3 -m patrol.replay` from the repository root to inspect the recorded decision counts.

## Optional camera evaluation

Use a local copy of the [model](https://github.com/FlagOpen/RoboBrain2.5) and a Python environment containing a compatible PyTorch build, Transformers with Qwen3-VL support, Accelerate and Pillow. Model loading uses local files only. Review the license of any weights you supply.

```sh
python3 -m patrol boxes --weights /path/to/weights --images /path/to/views --trace
```

Supply JPEGs named `001.jpg`, `002.jpg`, and so on for **multi-candidate decisions** in order, including decisions skipped by the model. A skipped decision consumes a number but needs no image. Capture the view at the start of each planned leg with the corresponding yaw. The first yaw is east. An unrelated photograph invalidates the comparison. This mode reads supplied images. The simulated camera below can generate them during a run. A missing image or unavailable backend leaves the geometry choice in place.

The CLI is a batch evaluator. The deadline rejects slow results after the call returns. In the articulated simulator a separate inference process has a bounded response window, simulation time is paused during scoring and dynamic conflicts bypass ranking. Timing and margin thresholds are experiment settings. This package has no actuator interface.

## Simulated camera

Use a fresh Python environment for the optional runtime. Install PyTorch for your device using the [official selector](https://pytorch.org/get-started/locally/). Install the remaining libraries, then run from the repository root.

```sh
python3 -m pip install mujoco pillow transformers accelerate
python3 -m patrol boxes --camera views
python3 -m patrol boxes --camera reviewed --weights /path/to/weights --trace
```

On a headless NVIDIA workstation set `MUJOCO_GL=egl` before running. The output directory must be new for every invocation. Add `--offload` to place the language layers in CPU memory with Accelerate when CUDA memory is limited. The reviewer warms up once with a neutral frame before timing the first comparison.

The scene is synthesized from the current occupied cells. A virtual camera sits at 0.46 m with 65 degrees vertical field of view. The renderer uses [MuJoCo's Python API](https://mujoco.readthedocs.io/en/stable/python.html). The portable planner advances a disk between grid cells. Only image formation uses MuJoCo in this example. The separate articulated experiments are described in the [evaluation](evaluation.md).

Check `reviews` in the JSON. The `captured` state means the camera ran without a model. The `camera_unavailable` and `unavailable` states preserve the baseline. A missing inference dependency can therefore leave a successful geometric mission with no model decisions.
