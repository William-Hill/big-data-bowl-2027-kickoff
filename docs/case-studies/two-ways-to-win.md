# Case study: two ways to win (exploratory)

Do Combine numbers predict how open a wide receiver gets on Sundays? This case study uses public data only. It names no players.

## Data

- Combine results: nflverse `combine` release (CC BY 4.0).
- Average separation, cushion, and target depth: nflverse `nextgen_stats` receiving release, season rows (`week == 0`), regular season, 2016 onward.
- Targets, catches, yards, and touchdowns: nflverse play-by-play.
- Route and coverage charting: nflverse `pbp_participation` (2023 onward only).
- No Big Data Bowl competition data is used.

Definitions from Next Gen Stats:

- **Separation:** yards between the receiver and the nearest defender at the catch or incompletion.
- **Cushion:** yards between the receiver and the defender lined up on him at the snap.

## League pattern

Sample: wide receivers with at least 100 career NGS targets and a Combine 40 (n = 162; n = 161 when weight is required).

| Comparison | r | 95% CI |
|---|---|---|
| 40 time vs separation | -0.17 | -0.31 to -0.01 |
| 3-cone vs separation (n = 92) | -0.09 | -0.29 to 0.11 |
| Shuttle vs separation (n = 100) | -0.05 | -0.25 to 0.15 |
| Target depth vs separation | -0.64 | |
| 40 time vs target depth | -0.26 | |
| 40 time vs separation, adjusted for target depth | -0.45 | -0.56 to -0.32 |
| Weight vs separation (n = 184) | -0.47 | -0.58 to -0.35 |

The non-obvious link: fast receivers are sent deeper, and deep targets have less separation. Target depth hides the speed effect until you adjust for it.

A linear model on 40 time, target depth, weight, and cushion explains about 70% of the variance in separation (n = 161). Cushion has the largest effect: each extra yard of cushion goes with about 0.29 more yards of separation (95% CI 0.21 to 0.37).

League separation also rose over time: about 2.65 yards in 2016-17 and about 2.9 yards in 2023-24.

## Two players

| | Player A | Player B |
|---|---|---|
| 40 time | 4.62 s | 4.40 s |
| Weight | 206 lb | 221 lb |
| Average separation | 2.85 yd | 2.28 yd |
| Average cushion | 6.4 yd | 5.8 yd |
| Average target depth | 11.5 yd | 12.6 yd |
| Targets 20+ yards downfield | 15% | 20% |
| Targets, catches | 180, 108 | 207, 108 |
| Receiving yards, touchdowns | 1,328, 11 | 1,400, 12 |
| Red-zone touchdowns | 7 of 26 targets | 8 of 25 targets |
| Quarterbacks thrown to him | 2 (92% from one) | 8 |

Player A gets more open. Player B wins when he is covered: the same 108 catches, more yards and touchdowns, a higher red-zone touchdown rate, and a deeper role, all while catching passes from eight quarterbacks.

Of the 0.57-yard separation gap, the model attributes about 0.19 yards to cushion, 0.11 to target depth, and 0.08 to weight. The 40 time favors Player B by about 0.15 yards. About 0.34 yards is not explained. Era explains some of that: Player B played when league separation was lower.

Player A's separation also varied a lot by season, from 2.14 to 3.17 yards.

## Caveats

- **Football:** separation is one way to win. Contested catches, depth, and the quarterback's timing also decide a target.
- **Data:** separation is measured only at the catch or incompletion. The 100-target filter drops receivers who never earned a role. Two players are n = 2.
- All results are exploratory.

## Workshop prompt

What part of the unexplained third of a yard could Combine sensor tracking measure? Release speed, change of direction, and deceleration are candidates.
