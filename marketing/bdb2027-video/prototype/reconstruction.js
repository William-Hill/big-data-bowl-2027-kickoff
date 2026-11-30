// An illustrative reconstruction of one public play-by-play row. These are hand-drawn paths, not tracking data:
// the only fixed points are the public facts (3rd & 13 at ATL 23, sack at ATL 35, fumble touched at ATL 41, recovery at ATL 44).
(function (global) {
  "use strict";

  const C = 26.65;
  const PLAY_SECONDS = 5;
  const ROSTER = [
    { label: "17", side: "offense", path: [[0, C, -5], [0.9, C - 0.3, -7.2], [1.8, C - 0.8, -8.4], [2.5, C - 2, -10.2], [3.0, C - 3, -11.6], [3.3, C - 3.3, -12], [5, C - 3.4, -12.4]] },
    { label: "RB", side: "offense", path: [[0, C - 2.4, -5.2], [0.7, C - 4.6, -4.2], [1.6, C - 8, -2], [2.6, C - 6, -6], [3.6, C - 2.6, -14], [4.6, C - 0.9, -20.4], [5, C - 0.5, -21]] },
    { label: "LT", side: "offense", path: [[0, C - 4.6, -1.2], [0.6, C - 5.8, -2.6], [1.2, C - 6.8, -4.4], [2.0, C - 6.4, -6.6], [3.0, C - 5.2, -9.5], [5, C - 3.6, -12]] },
    { label: "LG", side: "offense", path: [[0, C - 2.3, -1], [0.8, C - 2.6, -2.6], [2.4, C - 2.8, -3.6], [5, C - 2.4, -6]] },
    { label: "C", side: "offense", path: [[0, C, -0.9], [0.8, C, -2.4], [2.4, C + 0.2, -3.2], [5, C, -6]] },
    { label: "RG", side: "offense", path: [[0, C + 2.3, -1], [0.8, C + 2.5, -2.4], [2.4, C + 2.8, -3], [5, C + 2, -5.6]] },
    { label: "RT", side: "offense", path: [[0, C + 4.6, -1.2], [0.6, C + 5.6, -2.6], [2.4, C + 6.2, -4.4], [5, C + 5, -6.4]] },
    { label: "TE", side: "offense", path: [[0, C + 7, -1.2], [1, C + 7.8, 4], [2, C + 9, 10.5], [3, C + 7, 14], [5, C + 4, 8]] },
    { label: "X", side: "offense", path: [[0, 6, -0.8], [1, 6.4, 6], [2, 7, 13.5], [2.6, 9.2, 15.4], [3.4, 12, 14.8], [5, 16, 8]] },
    { label: "Z", side: "offense", path: [[0, 47, -0.8], [1, 46.6, 6], [2, 46, 13], [2.6, 43.5, 15], [3.4, 41, 15.4], [5, 36, 10]] },
    { label: "S", side: "offense", path: [[0, 40, -1], [0.8, 39.6, 4.4], [1.6, 36, 8.6], [2.6, 31, 11], [3.4, 29, 11.5], [5, 28, 6]] },
    { label: "27", side: "defense", hero: true, path: [[0, C - 8.6, 1.2], [0.5, C - 9.2, -0.8], [1.1, C - 9.6, -4.2], [1.7, C - 8.4, -7.6], [2.3, C - 6.4, -10.2], [2.9, C - 3.9, -11.6], [3.3, C - 3.2, -12.4], [5, C - 2.9, -12.9]] },
    { label: "11", side: "defense", recovers: true, path: [[0, C + 2.8, 5.4], [0.8, C + 2.6, 4.2], [1.6, C + 1.6, -1.5], [2.4, C + 0.8, -7], [3.2, C + 0.4, -12.5], [3.9, C + 0.1, -17.5], [4.6, C, -21], [5, C + 0.2, -21.4]] },
    { label: "DT", side: "defense", path: [[0, C - 1.4, 1], [0.8, C - 1.8, -1.6], [2.4, C - 2, -2.8], [5, C - 1.8, -5.8]] },
    { label: "DT", side: "defense", path: [[0, C + 1.6, 1], [0.8, C + 2, -1.4], [2.4, C + 2.2, -2.4], [5, C + 1.6, -5]] },
    { label: "DE", side: "defense", path: [[0, C + 6.4, 1.2], [0.7, C + 7.2, -1.6], [1.6, C + 7.6, -3.8], [2.8, C + 6.8, -6], [5, C + 3.6, -9]] },
    { label: "LB", side: "defense", path: [[0, C - 3, 5.6], [1, C - 4.8, 7.4], [2.4, C - 6.2, 8.4], [3.4, C - 5.6, 4], [5, C - 3, -6]] },
    { label: "CB", side: "defense", path: [[0, 6.2, 6.5], [1, 6.4, 8], [2, 7.6, 13], [2.6, 9.4, 14.8], [3.4, 12, 14], [5, 15, 8.5]] },
    { label: "CB", side: "defense", path: [[0, 46.8, 6.5], [1, 46.6, 8], [2, 46.2, 12.6], [2.6, 44, 14.4], [3.4, 41.6, 14.6], [5, 37, 9.5]] },
    { label: "NB", side: "defense", path: [[0, 40.4, 5.6], [0.8, 40, 6.4], [1.6, 36.8, 9], [2.6, 31.6, 11.6], [3.4, 29.6, 11.8], [5, 28.6, 7]] },
    { label: "FS", side: "defense", path: [[0, 20, 13.5], [1, 20.6, 15], [2.4, 22.6, 17], [3.6, 23.4, 13], [5, 24.4, 4]] },
    { label: "SS", side: "defense", path: [[0, 33.5, 13], [1, 33, 15], [2.4, 30.6, 16.4], [3.6, 29, 12], [5, 28, 3]] },
  ];
  // After the strip the ball pops loose, is touched near ATL 41, and is recovered near ATL 44.
  const LOOSE_BALL = [[3.15, C - 3.1, -12.1], [3.6, C - 1.6, -15], [4.0, C - 0.6, -18], [4.4, C - 0.1, -20.4], [4.6, C, -21]];
  const play = global.SyntheticData.sampleRoster(ROSTER, PLAY_SECONDS, 27);

  global.Reconstruction = {
    PLAY_SECONDS,
    STRIP_SECONDS: 3.15,
    RECOVERY_SECONDS: 4.6,
    play,
    looseBall: global.SyntheticData.sampleRoster([{ label: "ball", side: "ball", path: LOOSE_BALL }], 4.6, 1)[0],
    hero: play.find((player) => player.hero),
    recoverer: play.find((player) => player.label === "11"),
    quarterback: play[0],
  };
})(window);
