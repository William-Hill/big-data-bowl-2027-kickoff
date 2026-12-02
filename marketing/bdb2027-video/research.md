# Visual research: All-22 tracking-dot motion graphics

Checked on 2026-11-30. The reference the requester saw in private X favorites was not accessed. Every link below is public.

## Starred repositories

| Reference | What it contributes | License | Risk for this video |
|---|---|---|---|
| [boorish-sports/all-22](https://github.com/boorish-sports/all-22) | A Chrome extension that searches nflverse play-by-play and opens the matching clip in NFL Pro's film room. It is not a dot-visualization tool. Useful only as vocabulary: "All-22" means the coaches' wide view with all 22 players. | MIT code. Its index is derived from nflverse data (CC BY 4.0) and FTN charting. It depends on an NFL Pro subscription and undocumented endpoints. | Low if nothing is reused. Do not show NFL Pro film, screenshots, or its index in the video. |
| [petergyang/video-explainer](https://github.com/petergyang/video-explainer) | Explainer rules we adopted: land the hook in 3 seconds with sound off, follow one example end to end, labels of 1 to 4 words, keep labels above the 9:16 caption band, and a fresh-eyes check of a contact sheet. | MIT | Low. Ideas only, no code copied. |
| [zeative/motion-educator](https://github.com/zeative/motion-educator) | The render approach we copied in spirit: seek a paused timeline one frame at a time and pipe frames into FFmpeg so no frame drops. Also the portrait safe areas (about 230 px top, 430 px bottom, 150 px right at 1080x1920). | MIT | Low. `render/capture.mjs` is new code that follows the same idea. |
| [veedstudio/open-edit](https://github.com/veedstudio/open-edit) | Candidate timeline editor for the final cut: captions, music, and voiceover over the rendered MP4. | Apache-2.0 | Low for use as a tool. Check the bundled asset and font licenses before shipping exported templates. |
| [diffusionstudio/editor](https://github.com/diffusionstudio/editor) | Browser video editor; an alternative path for caption timing and export. | MPL-2.0 | Low for use as a tool. File-level copyleft only matters if we modify and redistribute its source. |
| [d3/d3](https://github.com/d3/d3) | Scales, easing, and transitions for a later version of the chart-to-field morph. The prototype does not need it yet. | ISC | Low. |
| [nflverse/nflverse-data](https://github.com/nflverse/nflverse-data) | Public play-by-play and roster data. Could supply public context such as a public play description. Not tracking data. | CC BY 4.0 | Medium. Allowed with attribution, but the video uses no nflverse values today. Credit nflverse if any value appears. |

## Public tracking-dot references

| Reference | What it contributes | License | Risk |
|---|---|---|---|
| [nfl-football-ops/Big-Data-Bowl](https://github.com/nfl-football-ops/Big-Data-Bowl) | The original 2019 Big Data Bowl tutorial that animates player dots on a field with `gganimate`. This is the canonical "dots moving on a field" look. | No license file found. It ships sample NFL tracking data. | High if copied. Use as a style reference only. Do not trace its play, its coordinates, or its images. |
| [asonty/ngs_highlights](https://github.com/asonty/ngs_highlights) | Public walk-through that plots and animates Next Gen Stats highlight plays: dot colors per team, trails, line of scrimmage. | No license file found. The data comes from NGS highlights. | High if copied. Style reference only. |
| [guga31bb/ngscleanR](https://github.com/guga31bb/ngscleanR) | Cleans tracking data so offense always moves the same direction. We adopted that convention: offense moves up the 9:16 frame. | MIT (DESCRIPTION: `MIT + file LICENSE`) | Low. Idea only. |
| [sportsdataverse/sportyR](https://github.com/sportsdataverse/sportyR) | Accurate field geometry: yard lines, hash marks, number placement. | GPL (>= 3) | Low. We use public field dimensions, not its code. |
| [thomasp85/gganimate](https://github.com/thomasp85/gganimate) | The grammar behind most public Big Data Bowl dot animations: states, transitions, shadows (trails). | MIT | Low. |
| [observablehq/plot](https://github.com/observablehq/plot) | Clean scatter and confidence-band styling for the "pattern or noise" chart. | ISC | Low. |
| [Next Gen Stats](https://nextgenstats.nfl.com/) and [NFL Operations: Next Gen Stats](https://operations.nfl.com/gameday/technology/nfl-next-gen-stats/) | The broadcast look of tracking graphics. Public high-level facts about player tracking. | NFL copyright and trademarks. | High if copied. Do not use NFL marks, team logos, or NGS graphics. Use "tracking data", not "Next Gen Stats", in on-screen text unless the NFL approves. |
| [NFL Big Data Bowl overview](https://operations.nfl.com/gameday/analytics/big-data-bowl/) and [Kaggle: NFL Big Data Bowl 2027](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027) | High-level public facts: the competition exists, it uses tracking data, it runs on Kaggle. | NFL and Kaggle terms. Competition data is CC BY-NC 4.0. | Medium. State only high-level facts. Show no data rows, values, or extracts. |
| [Kaggle notebook: plotting player position](https://www.kaggle.com/code/robikscube/nfl-big-data-bowl-plotting-player-position) | A widely shared notebook that draws the field and the dots in matplotlib. Confirms the conventions: green field, white yard lines, two team colors. | Notebook license not checked. The plotted data is competition data. | High for the images. Style reference only. |

## What the prototype takes from this research

1. Top-down field, offense moving up the frame, two team colors, one highlighted player.
2. Trails drawn as 10 Hz sample dots, so the viewer sees that tracking is a sequence of frames.
3. A scatter with a fit line and a 95% interval, labeled with sample size and EXPLORATORY.
4. Frame-by-frame capture into FFmpeg for deterministic renders.
5. 9:16 safe areas and a hook that reads without sound.

## Public facts for the feature cut

| Fact | Value | Source | License |
|---|---|---|---|
| 2027 question | "Uncover non-obvious linkages between Combine sensor tracking and regular-season NFL game performance" | [Kaggle competition overview](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027) | Quoted, high-level |
| Combine results | Rounded 40, height, weight, broad jump, and vertical for two anonymized WRs | [nflverse combine release](https://github.com/nflverse/nflverse-data/releases/tag/combine) | CC BY 4.0, credit on screen |
| Deep targets | 20+ air-yard targets and catches, 2016–2026; QB baseline to other targets | [nflverse pbp release](https://github.com/nflverse/nflverse-data/releases/tag/pbp) | CC BY 4.0, credit on screen |

The feature cut shows two real wide receivers, anonymized as Player A and Player B: no names, teams, seasons, or draft slots, and rounded measurables on screen. Shown values: 40, height, weight, broad jump, vertical, deep catches over deep targets (`air_yards >= 20`), and each quarterback's deep catch rate to other targets in the same season. The deep shot on the field is drawn by hand. It is not tracking data and not a specific real play. Method and caveats: `docs/case-studies/same-measurables-deep-ball.md`.

The NGS/AWS ad style is matched with generic elements only: a dark field, glowing dots, a scorebug, and callout cards. The cut uses no NFL, AWS, Next Gen Stats, or team logos, and no broadcast footage.

## Unresolved license questions

1. Can the video say "NFL Big Data Bowl" and show the Kaggle name? Both are trademarks. Confirm with the NFL Football Operations contact before paid promotion.
2. Can the video use the RenderATL and Cognition logos? Get brand files and approval.
3. Music and voiceover licenses are not chosen. Pick a royalty-free track with a license that covers paid social ads on LinkedIn, Instagram, and TikTok.
4. Fonts: the prototype falls back to system fonts. Pick a font with an OFL or commercial license before the final render.
5. If a later version wants a real public play description from nflverse, add CC BY 4.0 credit in the post copy.
- Real player name and likeness: naming one active player in an ad likely needs that player's written consent; six or more players needs an NFLPA group license. See the NFLPA group licensing FAQ.
- nflverse play-by-play is derived from NFL sources. Confirm that CC BY 4.0 credit is enough for a promotional asset.
- Team names and "NFL Combine" wording: confirm that naming teams and the Combine in an ad is acceptable without marks.
- Anonymized players can still be re-identified by matching 40 times and stat lines against public sources. Rounding lowers the risk but does not remove it.
