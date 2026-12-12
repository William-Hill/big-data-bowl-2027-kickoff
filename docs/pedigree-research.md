# School and recruiting history need separate fields

The supplied dataset has school and conference values for all 510 players.
We collected 47,984 public recruiting records across the 2010–2022 classes.
We found one candidate record for 403 players, multiple candidates for 49, and no candidate for 58.
These are name-based candidates, not 452 verified player links.
Four players share a candidate identity with another NFL player.
No recruiting candidate is approved for a performance model.

## Sources and collection

The College Football Data API supplies recruiting records with a recruit type, class year, stars, rating, and school commitment.
Its API needs a bearer token; this environment has no configured token.
We used the public SportsDataverse Parquet release for the collection.
Its publisher repository declares CC BY 4.0.
The competition data retains its separate CC BY-NC 4.0 license.

The public files include a recruit identifier, name, year, position, stars, grade, and team.
They do not include a recruit-type field.
We cannot assume that every row describes high-school recruitment.
The source contains 7,475 rows with missing stars across the collected classes.
Missing stars remain missing.

Sources:

- [CFBD recruiting interface](https://api.collegefootballdata.com/api/recruiting).
- [SportsDataverse recruiting release](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/cfb_recruits).
- [Source field documentation](https://cfbfastr.sportsdataverse.org/reference/load_cfb_recruits.html).
- [Publisher implementation](https://github.com/sportsdataverse/cfbfastR-cfb-data/blob/main/python/cfb_data_build/recruiting.py).
- [Publisher license](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/LICENSE).

## Four selected checks found two source conflicts

These four profiles form a selected pilot, not a random quality sample.
They cannot estimate the error rate of the full source.

| Player | Source check | Result |
| --- | --- | --- |
| Jonathan Mingo | 2019 high-school Composite profile: four stars, 0.9157 | The imported grade and stars agree within rounding. |
| Steve Avila | 2018 profile under Esteban Avila: three stars, 0.8502 | The sourced alias and imported values agree within rounding. |
| Tank Dell | 2018 high-school profile under Nathaniel Dell: two stars, 0.7792 | The imported 2018 row lists three stars, a different grade, and Houston. Keep the stages separate. |
| O'Cyrus Torrence | 2019 high-school Composite profile: three stars, 0.8302 | The imported record has missing stars and grade. Keep the source values missing. |

Houston's signing record describes Dell as a three-star recruit from Independence Community College.
That later assessment must not replace his high-school rating.
The imported schema does not explain the different assessment stage.
We preserved the source row and the separate sourced profile instead of silently overwriting either.

Torrence began at Louisiana before his transfer to Florida.
A record with only Florida cannot describe his full college development.
The [pilot file](pedigree-pilot.json) lists each source, rating service, class year, and college history.

## Rules for a later analysis

1. Define whether pedigree means high-school rating, first college, final college, or college conference.
2. Keep those facts in separate fields.
3. Use one rating service and one assessment stage for a comparison.
4. Record the assessment year and source URL.
5. Keep high-school, junior-college, and transfer ratings separate.
6. Match identity with more than a name.
7. Review nicknames, suffixes, position changes, and transfer histories.
8. Preserve all ambiguous candidates.
9. Keep an unknown rating separate from an explicitly unrated player.
10. Use the conference from the relevant college season.
11. Record the players lost through missing data.
12. Define the model and acceptance criteria before outcomes enter the new study.

The current importer ignores case and punctuation for candidate searches.
It applies only the sourced aliases in the pilot.
It preserves multiple matches and flags conflicts with the pilot.
It sets `ready_for_model` to false for every player.
It does not read NFL performance outcomes.

School can reflect competition, coaching, teammates, and selection of talented recruits.
A school relationship alone does not show that the school caused NFL success.
Recruiting stars measure an earlier assessment, often at a different body size or position.
Our Combine cohort also cannot estimate NFL success rates for all high-school recruits.

## Questions to specify next

The first candidate question is whether high-school ratings add prediction value after draft position and football role.
A second question is whether college context changes a relationship between Combine movement and NFL performance.
A third question compares players who started outside major programs with players from those programs throughout college.

Each question needs a fixed population and a performance measure.
The current guard/center sample remains too small, even if we add school information.
These are research questions, not executed comparisons.

## Reproduce the source audit

Install the repository's `cache` extra for PyArrow.
From the repository root, run:

```sh
PYTHONPATH=src python -m bdb2027.pedigree \
  --data-root "$BDB2027_DATA_ROOT" \
  --output outputs/pedigree \
  --download
```

The command downloads the public class files when no local copy exists.
It preserves file hashes and creates a local report under `outputs/pedigree/`.
The joined candidates and downloaded files remain local.
The raw competition files remain unchanged.
Later source releases can differ; compare their hashes before a reproduction claim.

Audit code commit: `c2c8eb4`.
Local audit: `outputs/pedigree/94ad49227c3e4e93/audit.json`.
