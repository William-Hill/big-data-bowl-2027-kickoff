# Case study: same measurables, different deep ball (exploratory)

Does a fast 40 predict who catches the deep ball? This case study uses public data only. It names no players. Every result is exploratory.

## Data

- Combine results: nflverse `combine` release (CC BY 4.0).
- Deep targets: nflverse play-by-play, regular seasons 2016–2026. A deep target is a pass attempt with `air_yards >= 20` and a named receiver.
- No Big Data Bowl competition data is used.

## League pattern

Sample: wide receivers with a Combine 40, at least 100 targets, and at least 10 deep targets (n = 195).

| Comparison | r | 95% CI |
|---|---|---|
| 40 time vs share of targets that are deep | -0.45 | -0.56 to -0.33 |
| 40 time vs deep catch rate | +0.03 | -0.11 to +0.17 |
| 40 time vs yards per deep target | -0.10 | -0.24 to +0.04 |
| 40 time vs yards after catch over expected | +0.04 | -0.10 to +0.18 |
| 40 time vs EPA per target | +0.04 | -0.10 to +0.18 |

A negative r means faster receivers have the higher value. With at least 50 deep targets (n = 92), the 40 vs deep catch rate is r = +0.21 (95% CI 0.00 to +0.39): the slower receivers caught slightly more deep balls.

| 40 quartile | WRs | Share of targets deep | Deep catch rate |
|---|---|---|---|
| 4.21–4.40 | 48 | 21.5% | 34.4% (1,249 of 3,629) |
| 4.40–4.47 | 48 | 17.4% | 38.8% (1,254 of 3,235) |
| 4.47–4.53 | 48 | 15.9% | 36.3% (1,027 of 2,827) |
| 4.53–4.75 | 51 | 14.1% | 37.2% (1,067 of 2,866) |

A fast 40 earns more deep targets. It does not predict more deep catches.

## Matched pair

Search: 114 WRs with at least 40 deep targets. A pair must match within 0.03 s on the 40, 5 lb, and 1 inch, and be close on the vertical, broad jump, and 3-cone where both have them. Deep target share must be within 6 points.

| | Player A | Player B |
|---|---|---|
| 40 | 4.50 | 4.52 |
| Height, weight | 6'2", 198 lb | 6'3", 194 lb |
| Broad jump | 124 in | 124 in |
| Vertical | 34.5 in | 37 in |
| Share of targets deep | 16% | 15% |
| Deep catches | 79 of 153 (52%, 95% CI 44–59%) | 23 of 63 (37%, 95% CI 26–49%) |
| Yards per deep target | 16.2 | 10.4 |
| His QBs' deep catch rate to other targets | 37% | 36% |
| Deep catch rate above that baseline | +15 points | +2 points |

The QB baseline uses the same passer and season, and only deep passes to other targets.

Player B is a normal deep receiver for his quarterbacks. Player A caught about 22 more deep balls than his quarterbacks' baseline predicts. The Combine numbers do not separate them.

## Hypothesis for the workshop

The deep ball rewards skills that a stopwatch and a tape measure do not record: ball tracking at full speed, speed kept late in the route, and body control at the catch point. The 10 Hz Combine sensors record every step. One testable question: does speed kept while the ball is in the air predict deep catch rate better than the 40?

## Caveats

- **Football:** throw placement, route type, and scheme still differ between the two players.
- **Data:** deep catch rate counts uncatchable throws, and the 40-target cutoff keeps only receivers who earned deep targets.
- **Sample:** the two 95% ranges overlap. Two players do not prove a pattern.
- **Re-identification:** the values are public. Someone can match them to the real players.
