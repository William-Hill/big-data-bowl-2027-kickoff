# Draft position, Combine profiles, and early NFL outcomes

Research date: December 11, 2026.
Status: exploratory research and descriptive audits.
This document proposes hypotheses. It does not report a validated predictor of elite performance.

## Initial evidence

The supplied cohort contains 510 players from the 2023–2025 draft classes.
Twelve players have a recorded All-Pro or original-ballot Pro Bowl selection.

| Recorded draft category | Players with an honor | Observed proportion | Wilson 95% interval |
| --- | ---: | ---: | ---: |
| First round | 6 / 38 | 15.8% | 7.4%–30.4% |
| Later rounds | 6 / 345 | 1.7% | 0.8%–3.7% |
| No recorded draft pick | 0 / 127 | 0.0% | 0.0%–2.9% |

First-round players have more recorded recognition in this cohort.
This comparison does not adjust for position, draft class, opportunity, or award role.
Wilson intervals assume independent binomial observations.
They do not correct cohort selection or unequal follow-up.
The comparison does not establish that draft position causes recognition.

The remaining 32 first-round players have no recorded honor in this snapshot.
That fact does not establish failure or rule out later career success.

## Aaron Donald suggests a specific question

Donald had an unusual combination of size, speed, and strength.
NFL reports describe him as undersized for defensive tackle.
They record these 2014 Combine results:

| Measurement | Result |
| --- | ---: |
| Weight | 285 pounds |
| Forty | 4.68 seconds |
| Three-cone | 7.11 seconds |
| Bench press | 35 repetitions |

The NFL described his athletic performance as exceptional.
These sources do not support a general claim that he tested poorly.
They also do not supply an exact size percentile.

Sources: [NFL size profile](https://www.nfl.com/news/aaron-donald-brandin-cooks-among-undersized-combine-stars-0ap2000000329357)
and [NFL Combine assessment](https://www.nfl.com/news/jadeveon-clowney-aaron-donald-shine-michael-sam-struggles-0ap2000000328922).

The Rams selected Donald 13th overall.
He earned three Defensive Player of the Year awards and eight first-team All-Pro selections.
His career supplies one historical example, not a predictive rule.
He is absent from the supplied 2023–2025 cohort.

Source: [Rams retirement record](https://www.therams.com/news/aaron-donald-announces-retirement).

The resulting question is specific:
Do players with smaller bodies but exceptional movement outperform expectations from their draft position?
Defensive tackles and edge rushers need separate body-size comparisons.

## What the research supports

**Draft preference and NFL production can depend on different traits.**
Mulholland and Jensen studied 315 tight ends from 1999–2013.
Their models separated draft order from career performance.
They found that the strongest draft predictors did not always match the strongest career predictors.
Their historical, single-position result supplies a hypothesis for this cohort.

Source: [Original tight-end study](https://doi.org/10.1515/jqas-2013-0134).

**A measurable can relate to one football outcome without predicting every outcome.**
A study of 276 running backs and 447 receivers examined 2000–2009 Combine data.
It found a receiver relationship between vertical jump and receiving yards per reception after several controls.
That outcome differs from separation at the pass event.
The older result requires a new test on our players.

Source: [Original Combine performance study](https://doi.org/10.1519/jsc.0000000000001202).

**The broader evidence is mixed.**
A 2023 systematic review retained 68 articles.
It found mixed evidence about Combine measures and later success.
The review does not support automatic conversion from athletic outlier to NFL star.

Source: [Systematic review](https://doi.org/10.1080/02640414.2023.2207853).

**The existing NGS scores require care.**
The NFL separates size, athleticism, and college production in its draft model.
Its 2023 documentation states that some athleticism scores use estimates when players skip drills.
Our CSV does not identify which scores use estimates.
A populated score does not establish that the player completed every test.

Sources: [NGS model description](https://www.nfl.com/news/next-gen-stats-draft-model-can-predict-prospects-pro-success-0ap3000001103347)
and [2023 score documentation](https://www.nfl.com/news/2023-nfl-draft-rb-bijan-robinson-qb-bryce-young-headline-next-gen-stats-six-can-).

**Performance above draft expectations differs from financial value.**
Massey and Thaler compare draft prices with performance and compensation.
This dataset contains no player salary or contract-cost fields.
Use “production above draft expectations” for our analysis.

Source: [Original draft-value study](https://pubsonline.informs.org/doi/10.1287/mnsc.1120.1657).

## What the supplied data can support

Use `combine_position` for the five competition groups.
Retain `nfl_position` for role comparisons.
Six players map to a different NFL group or an unsupported NFL role.

| Combine group | Players | First-round players | Players with any recorded honor | Complete six-test profiles |
| --- | ---: | ---: | ---: | ---: |
| DB | 122 | 5 | 2 | 19 |
| DL | 118 | 9 | 4 | 31 |
| OL | 121 | 17 | 2 | 43 |
| TE | 42 | 0 | 0 | 12 |
| WR | 107 | 7 | 4 | 25 |
| Total | 510 | 38 | 12 | 130 |

The six tests are the ten-yard split, forty, vertical jump, broad jump, three-cone, and short shuttle.
Only 130 players have all six measurements.
All 510 have an athleticism score.
Three of the twelve honorees lack a recorded forty time.
A mandatory forty-time baseline excludes those three players.

The career file records snaps, active games, starts, and honors.
Snaps and starts describe opportunity.
Position-specific play outcomes describe other aspects of production.
Keep these concepts separate.

### Coverage limits

The cohort is not a complete census of NFL draft classes.
For example, it omits Sam LaPorta and Brock Bowers.
Both earned All-Pro recognition during the covered seasons.
Their absence explains why zero TE honorees cannot describe the entire NFL.
The reason for their absence remains unverified.

Sources: [Lions record for LaPorta](https://www.detroitlions.com/news/5-lions-named-to-2023-all-pro-team-stbrown-sewell-laporta)
and [Raiders record for Bowers](https://www.raiders.com/news/brock-bowers-named-associated-press-2024-nfl-all-pro-first-team).

“First at his position” requires the complete NFL draft order.
The first player present in this CSV can differ from the first player actually selected.
Use the recorded round for first-round comparisons.
Do not substitute an overall-pick cutoff for the recorded round.

### Award-role limits

Two of the four WR honorees earned first-team recognition as punt returners.
These players are Marvin Mims and Chimere Dike.
Those awards do not establish elite receiving production.
Keep special-teams recognition separate from receiving recognition.

Sources: [Broncos award record](https://www.denverbroncos.com/news/pat-surtain-ii-quinn-meinerz-marvin-mims-jr-named-ap-first-team-all-pros-zach-allen-and-nik-bonitto-earn-second-team-honors)
and [Titans award record](https://www.tennesseetitans.com/news/titans-dt-jeffery-simmons-returner-chimere-dike-named-first-team-all-pro).

An additional discrepancy needs review.
The CSV records zero second-team selections for Mims.
The Broncos report second-team recognition during his rookie season.
Reconcile the field definition and award coverage before using award counts as model labels.
Keep the original CSV unchanged.

### Exposure limits

The games table contains 272 regular-season games for each season from 2023 through 2025.
The career file has no explicit snapshot date or award-season column.
Verify its cutoff before interpreting cumulative totals.
Use the rookie season for an equal-window production comparison.
Use draft-class strata for descriptive career and honor comparisons.

## Forward and reverse analyses

The forward analysis starts with every eligible player.
It asks whether draft position and Combine measurements predict later opportunity or production.
Keep players with zero observed opportunity when the source coverage establishes a true zero.
Treat missing measurements separately.

The reverse analysis starts with high production relative to draft expectations.
Estimate expected production from draft position, class, and role.
Calculate each player's residual from a prediction that excludes that player.
Inspect large positive residuals alongside comparable players with ordinary or negative residuals.
This comparison avoids a profile gallery that contains only successful players.

The local research includes profiles for all twelve recorded honorees.
Each percentile records its reference count.
The profiles use the supplied Combine group and draft class.
A second comparison uses NFL roles.
These profiles generate hypotheses; they do not validate them.

Jaxon Smith-Njigba supplies a useful public example of a specific athletic strength.
The Seahawks report a 6.57-second three-cone and a 3.93-second shuttle.
Both led the 2023 receiver group.
This example motivates an agility question, without requiring every athletic test to be exceptional.

Source: [Seahawks Combine report](https://www.seahawks.com/news/three-things-to-know-about-seahawks-first-round-pick-jaxon-smith-njigba).

## Proposed hypotheses

| ID | Hypothesis | Test and main limits |
| --- | --- | --- |
| H1 | Earlier selections receive more rookie opportunity. | Compare rookie snaps or recorded opportunities within class and position. Team depth and injuries also affect opportunity. Verify source coverage before assigning zeros. |
| H2 | Athletic outliers add predictive value beyond draft position. | Add one recorded test or one defined sensor feature to the draft baseline. Keep the same players. Missing tests and football roles limit interpretation. |
| H3 | Exceptional movement can offset smaller body size. | Test a prespecified size-by-movement interaction within a role. Keep size and athletic percentiles separate. Small role samples and unmeasured technique limit interpretation. |
| H4 | College production adds more information than an athleticism score alone. | Compare the two NGS dimensions on identical players. Verify score dates and estimated inputs. College competition and NFL opportunity remain different environments. |
| H5 | Positive production residuals share a specific movement trait. | Inspect residuals in development data. Freeze one trait before validation. Scheme and quarterback effects remain uncontrolled; selected success stories cannot validate the trait. |

Use H1 to establish the draft baseline.
Use H2 for the first direct Combine-to-production experiment.
Use H3 and H5 to test the Donald-style question after a football review of the movement feature.
Keep the competition requirement: the eventual BDB example must connect Combine sensor data to regular-season performance.

### Outcome choices

| Position | Initial production measure | Football and data limits |
| --- | --- | --- |
| WR | Receiving yards per recorded route | Route depth and quarterback play affect production. Verify receiving-yard zeros and route coverage. |
| TE | Receiving production and pass-protection outcomes, separately | Blocking roles differ. The supplied cohort lacks recognized TE examples and complete position coverage. |
| DL | Sacks per eligible defensive pass opportunity | Alignment and scheme affect production. Verify the opportunity definition and missing sack flags. |
| OL | Allowed-pressure fraction on known pass-protection rows | Assignments and release time affect attribution. Keep missing flags outside the denominator. |
| DB | Opportunity first; coverage efficiency after assignment validation | Coverage roles differ. Validate the receiver assignment before attributing receiving production to a defender. |

These are proposed measures, not completed calculations.

## Rules for the next experiment

1. Freeze one outcome and one feature before the model comparison.
2. Separate body dimensions from athletic performance.
3. Define an outlier against a stated peer group and reference count.
4. Use the same players for baseline and extended models.
5. Fit transformations and percentile thresholds on development data.
6. Report missing measurements and excluded players.
7. Retain every hypothesis result.
8. Keep recognition and position-specific production as separate outcomes.

The current audit inspected names, honors, and profiles.
Later tests on these same records remain exploratory.
Use new outcomes or genuinely uninspected data for an independent replication.

## Local evidence

The raw competition data remains local.
The following ignored files preserve this audit:

- `outputs/draft-research/audit.py`
- `outputs/draft-research/data-audit.json`
- `outputs/draft-research/profiles.py`
- `outputs/draft-research/honoree-profiles.json`

The audit records source hashes.
Synthetic checks verify percentile direction and missing-value behavior.
The profile output preserves missing tests instead of assigning poor percentiles.

```sh
.venv/bin/python outputs/draft-research/audit.py \
  "$BDB2027_DATA_ROOT" outputs/draft-research/data-audit.json
.venv/bin/python outputs/draft-research/profiles.py \
  "$BDB2027_DATA_ROOT" outputs/draft-research/honoree-profiles.json
```

These commands require the local scripts above.
The scripts and player profiles remain outside git.
