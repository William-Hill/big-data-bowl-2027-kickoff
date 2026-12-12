# Big Data Bowl workshop

December 17, 2026, 6:00–8:30 PM. RenderATL × Cognition.

The workshop teaches a process for reproducible exploratory analysis.
The agent helps implement the process. A person reviews the definitions, evidence, and conclusion.

## Schedule

| Time | Activity |
| --- | --- |
| 6:00–6:10 | State the outcome. Introduce the competition and the free Devin credits. |
| 6:10–6:25 | Map OSEMN to the analysis tasks. Explain the six-step process from the research notes. |
| 6:25–6:40 | Read the fixed plan. Define the population, feature, outcome, and baseline. |
| 6:40–6:55 | Invoke the repository Skill. Run the synthetic tests. Inspect a duplicate-key test. |
| 6:55–7:10 | Run the real-data example. Inspect the exclusions and the detector plot. |
| 7:10–7:25 | Review the comparison and its limitations. Show the planned sensitivity result. |
| 7:25–8:10 | Let each attendee choose one feature change. Record its definition before execution. |
| 8:10–8:30 | Inspect the saved evidence. Reproduce one result. Discuss the conclusions. |

## Demonstration

1. Open `/workshop` on the local Bench server.
2. Open `/experiment-library.html` for the hypotheses, analyses, results, and process map.
3. State the hypothesis and prior data exposure before each execution.
4. Use `/study.html` to explain the sensor measurement and its limits.
5. Use `/athleticism.html` to show the complete staged workflow.
6. Use `/case-lab.html?case=opportunity` to distinguish chances to play from performance.
7. Use `/case-lab.html?case=interior` to show the sample requirement.
8. Use `/case-lab.html?case=pedigree` to inspect source conflicts before a model.
9. Download the evidence.
10. Inspect the saved hashes and reproduction command.

Use the local video if the live demonstration fails.
Open `/experiment-library.html#recordings` for the promo, complete demonstration, and individual captures.
Each receipt identifies its source execution and any cached replay.
The source deck requires the local server.
See [the complete experiment and recording guide](experiment-workshop.md).

## Result from the completed example

The fixed comparison includes 62 of 97 wide receivers with the comeback drill.
The exclusions remove 29 players with too few plays, one missing feature, and five missing forty times.

| Measure | Result | Players |
| --- | --- | ---: |
| Turn speed after linear adjustment for forty | r = −0.098; 95% interval −0.342 to +0.157 | 62 |
| Forty-only validation error | MAE = 0.326 yards | 62 |
| Forty plus turn-speed validation error | MAE = 0.324 yards | 62 |
| Adjusted correlation with at least 50 plays | r = −0.013; 95% interval −0.280 to +0.256 | 55 |

The result does not meet the planned criteria.
It does not establish that the feature has no value.
The validation errors are descriptive. They have no independent test-set uncertainty interval.

The baseline correlation uses negated forty time, so faster means larger.
The regression uses the original time in seconds.
Keep this sign convention clear when you explain the result.

## Detector review

The first valid attempt has a detected turn at 3.3 seconds.
Its speed is 3.777 yards per second at that point.
Its maximum speed is 8.233 yards per second.
This is one audit example, not a population result.

The detector selects a heading-rate peak near a reduction in speed.
A football reviewer must check the intended movement phase.
Higher speed at that point does not necessarily mean better route execution.

## Three separate checks

Data tests check schemas, keys, filters, and calculations.
The synthetic example has known answers.
A duplicate player-play key produces a contract failure.

Agent evaluations require repeated tasks with independent expected answers.
This example records one agent-assisted workflow.
It does not measure Devin's general accuracy.

Statistical checks assess the football hypothesis.
They use the same players, a baseline, validation errors, and a planned sensitivity.

## Limits to state aloud

The NFL outcome averages multiple route types.
Route assignments, coverage, and quarterback timing remain uncontrolled.
Missing Combine measurements and unequal opportunities affect the cohort.
The generic detector still requires football review.
The analysis is exploratory and does not establish causation.

## Cognition features

Use the repository Skill during the workshop.
Show Review 2.0 and OpenTelemetry as documented follow-up options.
Keep Bots and Cloud GPUs in the optional discussion.
The example does not invoke a hosted Review, a Bot, or a telemetry collector.

See `cognition-workshop-features.md` for the current primary sources.
See `web-platform.md` for the commands and recording instructions.

## Follow-up search

The follow-up defined 69 candidate comparisons.
Twenty-nine had enough players for the recorded split.
No candidate met the discovery selection rule.
The workflow did not evaluate the reserved outcomes.

See `hypothesis-search-results.md` for the methods, failed criteria, and reproduction commands.
Keep the original demonstration. The search does not supply a supported replacement.

## Athleticism experiment

Use `/athleticism.html` for the complete six-stage workflow.
This example tests vertical jump beyond draft position on rookie receiving yards per route.
It contains 52 eligible receivers.
The added feature reduces primary error by 1.2%, which fails the planned criteria.
The sensitivity contains 43 receivers and increases error by 3.1%.

Open `/athleticism-video.html` for the full recording and the teaser.
Both videos show actual executions without cached model results.
The deck includes the teaser as a separate example.
See `athleticism-demo.md` for the process, limits, commands, and starter hypotheses.
