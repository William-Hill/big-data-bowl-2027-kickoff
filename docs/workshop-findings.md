# Football examples for the workshop

These notes separate chances to play, production, and evidence about player ability.
Each example states what the numbers can support.

## Mingo and Dell show why chances and production differ

This is a selected illustration of two receivers in the 2023 regular season.
These public season totals are separate from our competition-data calculations.

| Measure | Jonathan Mingo | Tank Dell |
| --- | ---: | ---: |
| Overall draft pick | 39 | 69 |
| Games played | 15 | 11 |
| Targets | 85 | 75 |
| Catches | 43 | 47 |
| Receiving yards | 418 | 709 |
| Receiving touchdowns | 0 | 7 |
| Receiving yards per target | 4.9 | 9.5 |

A target means that the quarterback directed a pass toward the receiver.
Mingo received ten more targets.
Dell produced 291 more receiving yards.
For this illustration, Dell produced more yards per target: `709 / 75`, compared with `418 / 85`.

That does not isolate receiver ability.
The players had different quarterbacks, routes, and offenses.
Injuries also changed their seasons.
Mingo's foot injury ended his season before the final game.
Dell's leg injury ended his season after 11 games.
The comparison does not show that draft position caused either player's opportunities or production.

The sentence for the audience is:

> Mingo received more targets, but Dell produced more yards from fewer targets.
> More chances to play do not automatically mean better production.

Sources:

- [2023 receiving totals and targets, Pro Football Reference](https://www.pro-football-reference.com/years/2023/receiving.htm).
- [2023 receiving totals, Carolina Panthers](https://www.panthers.com/team/stats/2023/reg).
- [2023 receiving totals, Houston Texans](https://www.houstontexans.com/team/stats/2023/reg).
- [Mingo's selection at 39](https://www.panthers.com/news/wr-jonathan-mingo-ole-miss-in-the-second-round-nfl-draft).
- [Dell's selection at 69](https://www.houstontexans.com/news/texans-trade-up-to-69th-pick-to-select-wr-tank-dell-2023-nfl-draft).
- [Mingo's season-ending injury](https://www.panthers.com/news/wideout-jonathan-mingo-placed-on-ir-with-foot-injury).
- [Dell's season-ending injury](https://www.houstontexans.com/news/tank-dell-done-for-2023-regular-season-should-be-ready-for-offseason-program).

## Define better performance for the football job

| Job | Chances to contribute | One performance measure |
| --- | --- | --- |
| Receiver | Routes or targets | Receiving yards per route or per target |
| Pass protector | Eligible pass-protection plays | Pressures allowed per 100 such plays |
| Pass rusher | Eligible rushes | Pressures generated per 100 such rushes |

A rate prevents a larger play count from automatically producing a larger performance total.
A rate still depends on the job, opponent, and teammates.
Targets are not the same as routes.
Neither is the same as every pass play on which a receiver appears.

To measure performance relative to draft position, first predict the chosen outcome from draft pick and relevant football context.
Fit that prediction without the players used to test it.
Then compare each player's actual result with the prediction.
More yards than expected can indicate better receiving production.
Fewer pressures allowed than expected can indicate better pass protection.
An unusual result needs review before we call a player better or overlooked.

## The draft-position result concerns chances to play

Our exploratory study used 328 players and 71,801 appearances on eligible pass plays.
Earlier draft picks generally appeared on more such plays.
Draft position reduced prediction error by 11.57% beyond position group.
That percentage describes prediction accuracy; it does not describe an increase in playing time.
The model became less accurate for defensive linemen.

Coaching decisions and injuries affect these chances.
The dataset omits players and records, so these counts are not complete NFL snap totals.
See [the complete result](opportunity-results.md).

## The guard and center test needs more players

The question was whether faster short-shuttle times improve predictions of pressure allowed beyond draft position.
The test also accounted for whether the listed position was guard or center.
The plan required at least 30 players before a model comparison.

| Check | Primary | Stricter check |
| --- | ---: | ---: |
| Required plays per player | 100 | 200 |
| Eligible players | 18 | 16 |
| Eligible pass-protection records | 7,742 | 7,387 |
| Recorded pressures allowed | 599 | 565 |

The data checks completed, but both samples fell below the planned minimum.
We did not fit the prediction models or test the association.
This result does not show that shuttle time has no value.
It shows that this dataset cannot answer the planned question with enough eligible players.

Quarterback timing and protection schemes affect pressure allowed.
Missing workout measurements and incomplete play records also reduce this sample.
See [the fixed plan](interior-line-plan.json) and [the full result](interior-line-results.md).

The sentence for the audience is:

> We found 18 eligible guards and centers.
> Our plan required 30, so we kept the question open.

## Pedigree needs a date and a definition

We found school and conference fields for all 510 players in the supplied dataset.
We also collected public recruiting records and checked four selected player profiles.
These checks do not establish that school or recruiting stars predict NFL production.

| Player | High-school Composite stars | First college | Final college before the NFL |
| --- | ---: | --- | --- |
| Jonathan Mingo | 4 | Ole Miss | Ole Miss |
| Tank Dell | 2 | Alabama A&M | Houston |
| Steve Avila | 3 | TCU | TCU |
| O'Cyrus Torrence | 3 | Louisiana | Florida |

Dell also attended Independence Community College.
Houston described him as a three-star recruit at that later stage.
That is a different assessment from his high-school rating.
Torrence's final school also hides the earlier part of his college career.

The sentence for the audience is:

> A star rating needs a source and a date.
> A player's final college does not tell his whole development story.

The [pedigree audit](pedigree-research.md) records the source conflicts and limits.
The [pilot records](pedigree-pilot.json) preserve the sources for each profile.
