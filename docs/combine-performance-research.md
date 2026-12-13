# What past research says about Combine results and NFL performance

Published research reports useful links between specific Combine tests and specific football jobs.
The findings do not support one rule for every position.
Some studies measure chances to play.
Others measure production, grades, or honors.
Those outcomes answer different questions.

This review supplies leads for exploratory workshop experiments.
It does not establish that these findings reproduce in our dataset.

## Explain our current result first

We counted the regular-season pass plays that each player took part in during his first NFL season.
Across 328 eligible players, we counted 71,801 appearances on pass plays.
A single NFL play can count for several players.
A receiver counts even if the quarterback throws to someone else.
The count does not tell us whether the receiver ran a good route.

Earlier draft picks generally appeared on more of these recorded pass plays.
The result fits the expectation that teams give early picks more chances.
It does not identify why they received those chances.
Injuries, roster depth, and coaches' decisions can affect the count.
The dataset also omits players and records.

The 11.6% figure describes prediction accuracy.
Our average prediction error fell from 151.70 to 134.14 recorded pass plays per player.
It does not mean that early picks played 11.6% more.
See `opportunity-results.md` for the complete exploratory result and exclusions.

For the original football question, we need a workout measure that helps identify better NFL performance after we account for draft position.
Draft position already reflects some information that scouts possess.
A useful workout test can add little once we know the draft pick.
The vertical-jump test did not meet that requirement for receiving yards per route among 52 receivers.
The forty-time test also failed the criteria for pass-play counts among 278 players.

## 1. A fast time means something different for a heavy running back

Bill Barnwell introduced Speed Score in 2008.
It combines a running back's weight with his official Combine forty time.
His example compared Brandon Jacobs, at 267 pounds, with the much lighter Ahmad Bradshaw.
Their forty times were nearly equal: 4.56 and 4.55 seconds.
The adjustment recognizes that Jacobs moved much more body mass at almost the same speed.

Barnwell examined running backs from the 1999–2008 Combine classes.
The article does not state the player count.
The 2008 prospects had no NFL outcomes at publication.
The article does not list the exact players in each correlation.

It reports correlations of about 0.45 between Speed Score and rushing production.
The corresponding raw forty correlations had an absolute value of about 0.36.
The outcomes included carries, rushing yards, and a measure of contribution above a replacement player.
These are reported historical associations, not a verified prediction improvement on new draft classes.

Football limit: Blocking, health, and workload affect a running back's production.
Data limit: The study excludes players without official Combine times and does not report a separate validation sample.
A correlation of 0.45 does not mean 45% prediction accuracy.
Cole's later analysis found different relationships with a different value measure.
That analysis is not a direct replication of Speed Score.

Our supplied position groups do not include running backs.
The transferable idea is to examine speed together with size.
We must not assume that the running-back formula works for defensive tackles or tight ends.

Source: [Barnwell, ESPN / Football Outsiders, April 9, 2008](https://espn.com/espn/print?id=3337822).

## 2. Quick changes of direction can matter for offensive linemen

The short shuttle requires a player to stop and change direction over short distances.
That movement resembles part of a lineman's job against a defender.
The resemblance supplies a football explanation to test; it does not prove the relationship.

Josh Norris reviewed more than 300 offensive linemen with shuttle results from 2010–2020.
He highlighted the fastest 24 players.
NFL teams drafted 21 of them.
He reported that those drafted players started 84% of their career games.
His eight Day 3 selections started 85% of their career games.
Examples included Jason Kelce, Matt Paradis, and Charles Leno.

The 84% figure is a share of career games started.
It is not a prediction accuracy or the percentage who became starters.
The statistic concerns selected fast testers and excludes the undrafted players from that calculation.
It also measures starts, which do not directly grade pass protection.

Kevin Cole supplied a separate analysis of the 2006–2019 Combine classes.
He compared workout measurements with draft position and his estimate of NFL player value.
He identified the short shuttle as a strong signal for guards and centers.
His article does not state the sample count or a prediction-error interval.
He estimated some missing drill values and applied a penalty to those estimates.
Comparisons between two sets of associations do not establish an added prediction benefit beyond draft position.

Football limit: Scheme, the opposing rusher, and the quarterback affect pass protection.
Data limit: Missing shuttle results and the selection of top testers can affect the apparent relationship.
Our next test can use the frequency of pressure allowed instead of starts.
We must verify which records identify a pass-protection assignment.

Sources: [Norris, 2022 Combine review](https://underdognetwork.com/football/2022-nfl-combine-why-it-matters)
and [Cole, February 28, 2023](https://www.unexpectedpoints.com/p/the-nfl-scouting-combine-drills-that).

## 3. Size and the broad jump can work together for edge rushers

Frank and colleagues analyzed Combine participants from 2000–2018.
Their final dataset included 260 edge rushers.
Body weight and broad-jump distance together distinguished players with frequent starts from those with few starts.
That comparison used the upper and lower quarters of the starts distribution.
It excluded players in the middle.
The full position count is not the sample count for that narrower comparison.

The broad jump measures how far a player jumps forward from a standing start.
The football idea is that a large player who can accelerate his body quickly can challenge a blocker.
The authors contrasted that result with the traits associated with draft selection.
Their draft model selected weight, forty time, and vertical jump.
Different tests related to draft selection and later starts.

The same paper included 230 players in its defensive-tackle group.
Faster forty times related to its criterion for multiple All-Pro or Pro Bowl honors.
The reported effect was small: about 3% of the between-group variance, with p = 0.016.
This is not an estimate of added production or an improvement beyond draft position.

Football limit: Interior defenders and edge rushers have different jobs.
A large interior defender can help by occupying blockers without collecting many sacks.
Data limit: The study selected predictors from the observed data and ran many comparisons.
It does not report validation on an independent draft class for these findings.
It also omitted some agility tests because too many players lacked measurements.

Aaron Donald illustrates why size and athleticism need separate descriptions.
At 285 pounds, he ran a 4.68-second forty and completed 35 bench repetitions.
The NFL described him as undersized with exceptional athletic results.
He did not test poorly in general.
His case supplies an example, not a predictive rule, and he is absent from our supplied cohort.

Sources: [Frank et al., Journal of Expertise, 2023, pages 140–150](https://www.journalofexpertise.org/articles/volume6_issue2/JoE_6_2_Frank_etal.pdf),
[NFL size profile](https://www.nfl.com/news/aaron-donald-brandin-cooks-among-undersized-combine-stars-0ap2000000329357),
and [NFL Combine assessment](https://www.nfl.com/news/jadeveon-clowney-aaron-donald-shine-michael-sam-struggles-0ap2000000328922).

## 4. A tight end's size can matter through blocking

Cole separated tight ends' value into run-blocking and receiving components.
He reported that the relationship with size came from run blocking.
His sample covers the 2006–2019 Combine classes; the article does not state the tight-end count.
A receiving-only measure can miss the contribution of a tight end whose main job is to block.

A related 2014 paper by Mulholland and Jensen compared draft selection with later tight-end performance and salary cost.
Its source population contained 315 tight ends from 1999–2013.
That count includes 250 Combine participants and 65 drafted players who did not attend.
The authors concluded that draft decisions placed too much weight on body size relative to the value measures they used.
This review checked the abstract and indexed data description, not every model or its effective sample size.
The two papers use different outcomes and methods; they do not establish a direct contradiction or replication.

Football limit: Receiving and blocking roles can produce different judgments about the same tight end.
Data limit: Cole estimates missing tests, and our cohort has incomplete coverage of successful tight ends.
We cannot reproduce a run-blocking claim with a pass-only outcome.
Our study must define the job before it selects a performance measure.

Sources: [Cole, 2023](https://www.unexpectedpoints.com/p/the-nfl-scouting-combine-drills-that)
and [Mulholland and Jensen, 2014](https://doi.org/10.1515/jqas-2013-0134).

## Other useful evidence and limits

Vincent and colleagues studied six positions from the 2005–2010 Combine classes.
The samples included 82 running backs, 59 defensive ends, and 72 defensive tackles.
Among running backs, forty time and broad jump together explained about 20% of the observed variation in total rushing yards.
The authors described Combine tests as modest predictors.
The accessible abstract does not establish an improvement beyond draft position on unseen classes.
Team support affects rushing yards, and the sample includes only players who subsequently reached the NFL.

Source: [Vincent et al., 2019, author repository abstract](https://digitalcommons.uri.edu/kinesiology_facpubs/89/).

SackSEER offers an example of a forecast built for one football job.
Its published 2024 description combines workouts with college production and projected draft position to forecast edge rushers' first five NFL seasons of sacks.
The description identifies the historical training years as 1998–2019 but does not supply the player count.
This review verified the published description and accessible method excerpts, not the full model or its validation results.
It does not verify the often-repeated claim that SackSEER is three times more accurate than draft position.
Sacks depend on rush opportunities, and historical totals require complete career records.

Source: [Schatz, ESPN, April 7, 2024](https://www.espn.com/nfl/story/_/id/39826558).

A 2023 preprint used 805 complete records from an initial 1,973 players in the 2013–2017 classes.
Its test result for future snap counts explained 17% of the variance, with an error of 1,210 snaps by the RMSE measure.
The authors judged this prediction weak.
This is a preprint, and snap totals still measure chances to play rather than quality on each play.
The large exclusion for missing data limits the population to which the result applies.

Source: [NFL Career Success as Predicted by NFL Scouting Combine, 2023](https://arxiv.org/html/2303.05774v1).

The NFL's 2020 model also treats positions separately and combines athleticism, size, and college production.
Its public description targets starter or Pro Bowl status within three seasons.
It supports a method for research; it does not establish our proposed pressure or receiving claims.
This review does not treat its selected examples as independent validation.

Source: [Next Gen Stats model description, 2020](https://www.nfl.com/news/next-gen-stats-draft-model-can-predict-prospects-pro-success-0ap3000001103347).

## Useful next questions for this workshop

These are candidate questions, not new results or completed experiment plans.

| Football question | Measure to investigate | Required check before execution |
| --- | --- | --- |
| Do guards and centers with quicker feet let defenders pressure the quarterback less often? | Short-shuttle time and pressure allowed per eligible pass-protection play | Separate tackles. Verify assignments, missing pressure flags, and sample sizes. |
| Do explosive edge rushers beat blockers more often? | Broad jump together with weight, then pressure per eligible pass rush | Separate interior defenders. Define rush opportunities and unblocked pressures. |
| Can a smaller defensive tackle's quickness offset his size? | Speed relative to weight, then pressure per eligible pass rush | Separate roles. Compare against a model that already includes draft pick, weight, and speed. |

Keep every comparison on the same eligible players.
Use draft position as the initial prediction to improve.
Define the criteria before execution.
Retain every result.
Fit each model without the draft class used to test it.
Use a later untouched class or external dataset before a stronger prediction claim.

These conventional tests can supply a reference for the workshop.
The eventual Big Data Bowl example must also test a feature from the Combine sensor data.
A football reviewer must check the movement measurement before we interpret its relationship with NFL performance.
The next small action is to audit the short-shuttle measurements and pass-protection records for guards and centers.
