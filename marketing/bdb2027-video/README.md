# Big Data Bowl 2027 workshop video prototype

A deterministic 9:16 Canvas prototype for the workshop marketing video. Combine cards become a scatter chart, and the chart dots become All-22 style player dots on a field. The short cut uses only synthetic players from a fixed seed in `prototype/tracks.js`. The feature cut (`?cut=feature`, 36 seconds) uses public nflverse facts (CC BY 4.0) about one real player and one real play. Its dots are a hand-drawn reconstruction, not tracking data. Neither cut uses competition data.

| File | Purpose |
|---|---|
| `research.md` | Public references, what each one gives, and license risk |
| `concept.md` | Motion concept, shot list, honesty labels, audio direction |
| `scripts.md` | 18-second and 40-second scripts with voiceover, on-screen text, and CTA |
| `prototype/index.html` | Browser prototype, 1080x1920, 18 seconds |
| `prototype/tracks.js` | Seeded synthetic cohort (n = 42) and 22-player play at 10 Hz |
| `prototype/chart.js` | Combine cards, scatter, fit line, 95% band, morph to field |
| `prototype/draw.js` | Field and drawing helpers |
| `prototype/scene.js` | Timeline, captions, readouts, CTA |
| `prototype/public-facts.js` | Feature cut: public Combine, play, and season facts with sources |
| `prototype/reconstruction.js` | Feature cut: hand-drawn 22-player paths that match the public play row |
| `prototype/feature-combine.js` | Feature cut: 4.47 hook, measurement cards, illustrative 10 Hz samples |
| `prototype/feature.js` | Feature cut: timeline, play, Big Data Bowl 2027 question, n = 1 beat, CTA |
| `render/capture.mjs` | Frame-by-frame capture into FFmpeg |

## Preview

```sh
cd marketing/bdb2027-video/prototype
python3 -m http.server 8765
```

Open `http://localhost:8765/` to loop the scene. Add `?t=9.5` for one still frame. Add `?luma=lu.ma/your-event` to show a link on the CTA. Add `?cut=feature` for the 36-second real-player cut.

## Render

Needs Node 20, FFmpeg, and a Chromium build. The script looks for `$CHROME_PATH` first, then the Playwright cache in `~/.cache/ms-playwright`.

```sh
cd marketing/bdb2027-video/render
npm install
npx playwright-core install chromium   # skip if Chromium is already cached
node capture.mjs                                   # out/bdb2027-short-draft.mp4, 30 fps
node capture.mjs --fps 60 --out ../out/short-60fps.mp4
node capture.mjs --luma lu.ma/your-event
npm run stills                                     # out/stills/*.png
node capture.mjs --cut feature                     # out/bdb2027-feature-draft.mp4, 36 s
npm run stills:feature
```

The output folder `out/` is ignored by git. The draft MP4 is about 2.3 MB, 1080x1920, 18 seconds, H.264, no audio.

## Add audio later

```sh
ffmpeg -i out/bdb2027-short-draft.mp4 -i voiceover.wav -i music.wav \
  -filter_complex "[2:a]volume=0.25[m];[1:a][m]amix=inputs=2:duration=first[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest out/bdb2027-short-mix.mp4
```

## Rules

- Keep the SYNTHETIC DATA tag, sample sizes, and EXPLORATORY labels on screen.
- In the feature cut, keep the RECONSTRUCTION tag, the "not tracking data" line, and the nflverse credit.
- Do not replace synthetic or reconstructed tracks with competition data. The competition data is CC BY-NC 4.0 and must not appear in public assets.
