# A missing frame can hide a movement peak

Audience: RenderATL engineers and football fans.
Time: 12 minutes.
Status: Synthetic demonstration. This lesson reports no football finding.

## The promise

By the end, you can stop an incomplete pose window from becoming a football claim.
You will save the evidence that explains the decision.

## The question

Can missing pose observations hide a movement peak?

A player's hips can move sideways during a repetition.
A gap in the observations can hide the largest movement.

We use 24 fictional players.
Each player has one constructed repetition.
Each repetition has six versions.
The 144 versions represent the same 24 fictional players.

The fixture contains three joints at 60 Hz for one second.
The joints represent the pelvis and two feet.
The metric measures lateral pelvis displacement from the midpoint of the feet.
We divide that distance by lateral foot spacing.
The result has no units.

This metric describes geometry.
It does not establish balance, technique quality, or NFL performance.
The fixture does not reproduce the competition's 133-point schema.

## The fixed experiment

The plan is `docs/pose-plan.json`.
Commit `9e02db2` saved the plan before execution.
We deliberately removed known peaks.
This is a counterexample, not an independent statistical discovery.

The naive calculation skips missing measurements.
It returns the largest remaining value.
The guard requires a complete window before it publishes a peak.
It checks endpoints, required joints, timestamps, and lateral foot spacing.

| Version | Fictional players | Mean peak understatement | Guard accepts | Guard rejects |
| --- | ---: | ---: | ---: | ---: |
| Complete reference | 24 | 0.0% | 24 | 0 |
| Nine frames absent around the peak | 24 | 30.8% | 0 | 24 |
| Pelvis joint absent in those frames | 24 | 30.8% | 0 | 24 |
| Early frames absent; peak remains visible | 24 | 0.0% | 0 | 24 |
| Final frame absent; peak remains visible | 24 | 0.0% | 0 | 24 |
| Seventeen frames absent around the peak | 24 | 55.5% | 0 | 24 |

Every complete reference recovers its known peak within floating-point precision.
Every primary gap understates its known peak.
The guard rejects all 120 incomplete versions.
It does not reconstruct their missing observations.

The control matters: an incomplete window can return the correct peak.
We still reject it because the measurement contract requires the full window.
In real data, we do not know what the missing frames contain.

These results describe constructed fixtures.
They do not estimate error rates in competition data.
They do not support a confidence interval for football players.

This image shows the first fictional repetition.
Its known peak is 0.570.
Its naive peak is 0.423.

![The complete synthetic reference and the observations with absent peak frames.](images/pose-gap.png)

## Run the lesson

1. Open `/case-lab.html?case=pose`.
2. Ask: “Would you trust a peak if several frames were absent?”
3. Show the plan and the synthetic-data label.
4. Ask the audience to predict the effect of a gap near the peak.
5. Run the known-answer checks.
6. Explain that a passing check establishes specific code behavior.
7. Generate the fixed fixtures.
8. Show the 24-player result.
9. Show the blue reference and the orange observations.
10. Explain why the graph leaves a break across the absent frames.
11. Show the early-gap control.
12. Ask: “Does a correct number prove that the input met the contract?”
13. Show the wider-gap sensitivity.
14. Download the evidence.

Use this timing:

| Time | Process stage | Teaching point |
| --- | --- | --- |
| 0–2 minutes | Specify | Define the metric before the calculation. |
| 2–4 minutes | Obtain and Scrub | Preserve absent observations. Test known answers and rejection cases. |
| 4–7 minutes | Explore and Model | Compare the same fictional repetitions. Keep every planned condition. |
| 7–10 minutes | Interpret | Explain why the guard rejects a plausible value. |
| 10–12 minutes | Preserve | Save the plan, inputs, code hashes, results, and reproduction command. |

## Keep three checks separate

Data correctness: the known peak and rejection cases test specific code behavior.

Agent behavior: a successful demonstration does not establish general agent reliability.
That requires separate repeated tasks and independent checks.

Statistical evidence: the fixture does not sample football players.
It supports no claim about player ability.

## Give the attendee one task

Add one synthetic case with an absent foot joint.
Use `measure_window` in `src/bdb2027/pose_measurement.py`.
Check that the result remains unavailable.
Keep the absent observation in the input.

The useful change is a tested measurement rule.
A new prediction model is outside this task.

## Reproduce the experiment

Run these commands from the repository root:

```sh
PYTHONPATH=src python -m pytest tests/test_pose_study.py tests/test_workshop_cases.py -q
PYTHONPATH=src python -m bdb2027.pose_study --output outputs/pose
```

Each run creates a separate directory.
The directory contains:

- `synthetic-inputs.jsonl`, with the generated inputs.
- `plan.json`, with the fixed configuration.
- `report.json`, with measurements, results, hashes, and an exact reproduction command.

The browser also exports aggregate evidence.
The evidence includes one fictional repetition for the graph.
The local recording contains the actual platform actions.
It has captions and no audio.

## Record the lesson

Start the Bench before you record.
Set `BENCH_URL` to its address.

```sh
BENCH_URL=http://127.0.0.1:8010 node scripts/video/record-cases.mjs pose
node scripts/video/preview-pose.mjs
```

The full capture lasts 72.60 seconds in the verified run.
The preview lasts 25.00 seconds.
Both keep normal playback speed.
The files remain in `outputs/cases/video/`.
The receipts contain hashes and the source execution.

## Transfer the lesson to the competition

The [2027 competition](https://sumersports.com/sumer-x-shrine-analytics-competition/) advertises pose data at 60 Hz.
Our earlier Combine data uses 10 Hz.
A 0.2-second gap spans about 12 frame intervals at 60 Hz.
The sampling rule must match the source.

Inspect the released data dictionary before you adapt this fixture.
Confirm the joint definitions, coordinate units, timestamp precision, and confidence fields.
Verify permission before you publish film or send data to a hosted agent.

Football caveat: the opponent and drill assignment affect a repetition.
Data caveat: contact can hide joints at the moment we want to measure.

## Close on the contribution

You have a measurement contract, tested rejection cases, and a saved evidence record.
Keep missing observations visible.
