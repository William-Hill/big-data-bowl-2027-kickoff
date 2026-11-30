// Each anonymized player's real sack (situation and yards from nflverse play-by-play), redrawn by hand.
// The paths are illustrative, not tracking data.
(function (global) {
  "use strict";

  const C = 26.65;
  const PLAY_SECONDS = 5;
  const S = global.SyntheticData;
  const SHARED = [
    { label: "RB", side: "offense", path: [[0, C - 2.4, -5.2], [0.7, C - 4.6, -4.2], [1.6, C - 8, -2], [2.6, C - 7, -3], [5, C - 6, -4]] },
    { label: "LT", side: "offense", path: [[0, C - 4.6, -1.2], [0.6, C - 5.8, -2.6], [1.2, C - 6.8, -4.4], [2.0, C - 6.4, -6.6], [3.0, C - 5.2, -8.5], [5, C - 4.6, -9]] },
    { label: "LG", side: "offense", path: [[0, C - 2.3, -1], [0.8, C - 2.6, -2.6], [2.4, C - 2.8, -3.6], [5, C - 2.6, -4.4]] },
    { label: "C", side: "offense", path: [[0, C, -0.9], [0.8, C, -2.4], [2.4, C + 0.2, -3.2], [5, C, -4]] },
    { label: "RG", side: "offense", path: [[0, C + 2.3, -1], [0.8, C + 2.5, -2.4], [2.4, C + 2.8, -3], [5, C + 2.4, -3.8]] },
    { label: "RT", side: "offense", path: [[0, C + 4.6, -1.2], [0.6, C + 5.6, -2.6], [2.4, C + 6.2, -4.4], [5, C + 5.6, -5]] },
    { label: "X", side: "offense", path: [[0, 6, -0.8], [1, 6.4, 6], [2, 7, 13.5], [2.6, 9.2, 15.4], [3.4, 12, 14.8], [5, 14, 12]] },
    { label: "Z", side: "offense", path: [[0, 47, -0.8], [1, 46.6, 6], [2, 46, 13], [2.6, 43.5, 15], [3.4, 41, 15.4], [5, 38, 13]] },
    { label: "S", side: "offense", path: [[0, 40, -1], [0.8, 39.6, 4.4], [1.6, 36, 8.6], [2.6, 31, 11], [3.4, 29, 11.5], [5, 28, 10]] },
    { label: "DT", side: "defense", path: [[0, C - 1.4, 1], [0.8, C - 1.8, -1.6], [2.4, C - 2, -2.8], [5, C - 1.8, -4]] },
    { label: "DT", side: "defense", path: [[0, C + 1.6, 1], [0.8, C + 2, -1.4], [2.4, C + 2.2, -2.4], [5, C + 1.8, -3.4]] },
    { label: "DE", side: "defense", path: [[0, C + 6.4, 1.2], [0.7, C + 7.2, -1.6], [1.6, C + 7.6, -3.8], [2.8, C + 6.8, -6], [5, C + 5, -7]] },
    { label: "LB", side: "defense", path: [[0, C - 3, 5.6], [1, C - 4.8, 7.4], [2.4, C - 6.2, 8.4], [3.4, C - 5.6, 6], [5, C - 4, 3]] },
    { label: "CB", side: "defense", path: [[0, 6.2, 6.5], [1, 6.4, 8], [2, 7.6, 13], [2.6, 9.4, 14.8], [3.4, 12, 14], [5, 14, 12.5]] },
    { label: "CB", side: "defense", path: [[0, 46.8, 6.5], [1, 46.6, 8], [2, 46.2, 12.6], [2.6, 44, 14.4], [3.4, 41.6, 14.6], [5, 38.6, 13.4]] },
    { label: "NB", side: "defense", path: [[0, 40.4, 5.6], [0.8, 40, 6.4], [1.6, 36.8, 9], [2.6, 31.6, 11.6], [3.4, 29.6, 11.8], [5, 28.6, 11]] },
    { label: "FS", side: "defense", path: [[0, 20, 13.5], [1, 20.6, 15], [2.4, 22.6, 17], [3.6, 25, 17], [5, 28, 16.4]] },
    { label: "SS", side: "defense", path: [[0, 33.5, 13], [1, 33, 15], [2.4, 30.6, 16.4], [3.6, 32, 16.4], [5, 33, 16.4]] },
  ];

  const LB = [[0, C + 2.8, 5.4], [1.2, C + 3.5, 8], [2.4, C + 5.5, 11], [3.4, C + 7, 13], [5, C + 6, 12]];
  const VERSIONS = {
    A: {
      qb: [[0, C, -5], [0.9, C - 0.3, -6.5], [1.8, C - 0.6, -7], [2.6, C - 1.6, -6.8], [3.0, C - 2.2, -6.4], [5, C - 2.4, -6.2]],
      hero: [[0, C - 8.6, 1.2], [0.5, C - 9.2, -0.8], [1.1, C - 9.4, -4], [1.7, C - 8, -6.6], [2.4, C - 5, -7.6], [3.0, C - 2.8, -6.9], [5, C - 2.5, -6.6]],
      te: [[0, C + 7, -1.2], [1, C + 7.8, 4], [2, C + 9, 10.5], [3, C + 7, 14], [5, C + 5, 12]],
      eventTime: 3.0,
    },
    B: {
      qb: [[0, C, -5], [0.9, C - 0.3, -7.2], [1.8, C - 0.8, -8.4], [2.7, C - 0.6, -9.4], [3.3, C - 0.9, -10], [5, C - 1, -10.2]],
      hero: [[0, C - 8.6, 1.2], [0.65, C - 9.2, -0.8], [1.43, C - 9.6, -4.2], [2.21, C - 8.4, -7.6], [2.99, C - 5.4, -10], [3.6, C - 1.8, -10.6], [5, C - 1.6, -10.6]],
      te: [[0, C + 7, -1.2], [1, C + 7.8, 4], [2, C + 9, 10.5], [3, C + 7.5, 13], [5, C + 6, 12]],
      eventTime: 3.6,
    },
  };

  function build(key) {
    const v = VERSIONS[key];
    const roster = [
      { label: "QB", side: "offense", qb: true, path: v.qb },
      { label: "TE", side: "offense", path: v.te },
      ...SHARED.slice(0, 9),
      { label: key, side: "defense", hero: true, path: v.hero },
      { label: "LB", side: "defense", path: LB },
      ...SHARED.slice(9),
    ];
    const play = S.sampleRoster(roster, PLAY_SECONDS, key === "A" ? 27 : 28);
    const ballAt = (s) => S.positionAt(play[0], s);
    return { ...v, play, hero: play[11], quarterback: play[0], ballAt, loose: () => false };
  }

  global.Reconstruction = { PLAY_SECONDS, A: build("A"), B: build("B") };
})(window);
