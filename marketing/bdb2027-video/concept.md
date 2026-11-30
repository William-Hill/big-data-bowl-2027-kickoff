# 9:16 motion concept: "One number becomes the whole move"

## Idea

A combine card shows one number: a 40-yard dash. The card collapses into one dot on a scatter chart of synthetic players. The chart asks "Pattern, or noise?" and shows its sample size and 95% interval. Then every dot flies onto an All-22 field and the play runs at 10 Hz, with trails. One highlighted rusher shows speed after the turn, with a sample-size warning and an uncertainty ring. The video ends on a Luma registration card.

## Format

- 1080x1920, 30 fps draft. Render at 60 fps for the final if motion looks choppy.
- Safe areas: about 230 px top, 430 px bottom, and 150 px right are covered by app UI. Headlines, captions, and labels stay inside.
- Type: headlines 86 px, captions 46 px (auto-shrink to fit), labels 22 to 30 px.
- Colors: night `#06111d`, turf `#0d3a2a`, offense `#7fdcff`, defense `#ff9f5a`, highlight `#ffd84d`.

## Honesty labels (always on screen)

| Label | Where | Why |
|---|---|---|
| SYNTHETIC DATA | Top right, every shot until the CTA | No competition data appears. |
| SYNTHETIC #07 · EDGE | Metric cards and the rusher readout | The player is fictional. |
| n = 42 synthetic players | Scatter chart | Sample size with every result. |
| r and 95% CI | Scatter chart | Uncertainty, not a headline claim. |
| EXPLORATORY | Scatter chart | Workshop rule 8. |
| 22 synthetic tracks · 10 Hz | Field | Shows what a track is. |
| n = 1 rep · not a trend | Rusher readout | One rep is not evidence. |
| ring ±0.6 yd: illustrative | Rusher readout | The ring shows the idea of position uncertainty, not a measured error. |
| All players and tracks shown are synthetic. Workshop results are exploratory. | CTA card | Closing disclosure. |

## Shot list (short cut, 18 s, as built in the prototype)

| Time | Shot | On-screen text | Motion |
|---|---|---|---|
| 0.0–3.0 | Combine cards | "A 40 time is one number." | A dot runs a 40-yard lane inside the first card, so frame 0 is readable and still moving. |
| 3.0–6.0 | Scatter chart | "Line up every player. Pattern, or noise?" | Cards shrink into dot #07. 42 dots pop in. The fit line and 95% band draw. Labels appear. |
| 6.0–8.0 | Chart to field | "Tracking shows the whole move." | 22 dots fly to a formation. The field and yard lines draw in. Other dots fade. |
| 8.0–13.5 | The play | Same headline, plus readout | Dots run at 10 Hz with trails. The ball is thrown. #07 shows speed, "THE TURN", and speed gain after the turn. |
| 13.5–18.0 | CTA | "Big Data Bowl 2027 Workshop · RenderATL × Cognition · REGISTER ON LUMA" | Field dims. Three steps appear. The button pulses. |

## The long cut adds

1. A second rep or a second player to compare, still synthetic, still labeled n.
2. A "data map" beat: nine file icons connect, without any file contents.
3. A Devin beat: a short terminal or notebook shot running `python scripts/first_link.py PASS_RUSH_DRILL --data-root data/fixture` on synthetic fixture data.

## Audio direction

- Music: 100–110 BPM, low drum hits. Cut shots on beats at 3.0, 6.0, 8.0, and 13.5 s.
- Sound design: soft ticks at 10 Hz during the play; a whoosh on the chart-to-field morph.
- Voiceover: calm, confident, one speaker. Captions match the voiceover word for word.
