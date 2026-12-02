// One illustrative deep shot per anonymized receiver, drawn by hand. Not tracking data and not a specific real play.
// Player A catches it with a step on the corner; Player B runs the same route and the pass falls incomplete.
(function (global) {
  "use strict";

  const C = 26.65;
  const PLAY_SECONDS = 4.5;
  const THROW = 1.9;
  const CATCH = 3.4;
  const S = global.SyntheticData;
  const ROUTE = [[0, 7, -0.6], [0.6, 7.2, 3], [1.4, 7.8, 10], [2.2, 8.4, 17.5], [3.0, 8.9, 23.5], [3.4, 9.1, 26]];
  const OFFENSE = [
    { label: "RB", side: "offense", path: [[0, C - 2.4, -5.2], [0.7, C - 4.6, -4.2], [1.6, C - 6, -3], [4.5, C - 5.6, -3.4]] },
    { label: "LT", side: "offense", path: [[0, C - 4.6, -1.2], [0.8, C - 5.6, -2.8], [2.0, C - 6, -4.6], [4.5, C - 5.6, -5.4]] },
    { label: "LG", side: "offense", path: [[0, C - 2.3, -1], [0.8, C - 2.6, -2.6], [4.5, C - 2.6, -3.8]] },
    { label: "C", side: "offense", path: [[0, C, -0.9], [0.8, C, -2.4], [4.5, C, -3.6]] },
    { label: "RG", side: "offense", path: [[0, C + 2.3, -1], [0.8, C + 2.5, -2.4], [4.5, C + 2.5, -3.6]] },
    { label: "RT", side: "offense", path: [[0, C + 4.6, -1.2], [0.8, C + 5.6, -2.8], [4.5, C + 5.8, -5]] },
    { label: "TE", side: "offense", path: [[0, C + 7, -1.2], [1, C + 7.8, 4], [2, C + 9, 10.5], [4.5, C + 8, 12]] },
    { label: "Z", side: "offense", path: [[0, 47, -0.8], [1, 46.6, 6], [2, 46, 12], [3, 44, 14], [4.5, 42, 14]] },
    { label: "S", side: "offense", path: [[0, 40, -1], [1, 39.6, 5], [2, 37, 9], [3, 35, 11], [4.5, 34, 11]] },
  ];
  const DEFENSE = [
    { label: "DE", side: "defense", path: [[0, C - 6.4, 1.2], [0.7, C - 7.2, -1.6], [1.6, C - 7.4, -4], [4.5, C - 6.6, -5.4]] },
    { label: "DT", side: "defense", path: [[0, C - 1.4, 1], [0.8, C - 1.8, -1.6], [4.5, C - 2, -2.8]] },
    { label: "DT", side: "defense", path: [[0, C + 1.6, 1], [0.8, C + 2, -1.4], [4.5, C + 2.2, -2.6]] },
    { label: "DE", side: "defense", path: [[0, C + 6.4, 1.2], [0.7, C + 7.2, -1.6], [1.6, C + 7.4, -3.8], [4.5, C + 6.4, -5.2]] },
    { label: "LB", side: "defense", path: [[0, C - 3, 5.6], [1.5, C - 5, 8], [4.5, C - 6, 9]] },
    { label: "LB", side: "defense", path: [[0, C + 3, 5.4], [1.5, C + 5, 8], [4.5, C + 6, 9]] },
    { label: "CB", side: "defense", path: [[0, 46.8, 6.5], [1, 46.6, 8], [2, 46.2, 12.6], [3, 44, 14.4], [4.5, 42.4, 14.6]] },
    { label: "NB", side: "defense", path: [[0, 40.4, 5.6], [1, 40, 6.4], [2, 37.4, 9.4], [3, 35.4, 11.6], [4.5, 34.6, 11.8]] },
    { label: "FS", side: "defense", path: [[0, 26, 15], [1, 24, 17], [2, 20, 20], [3, 15, 23.5], [3.4, 13, 25], [4.5, 11, 26.5]] },
    { label: "SS", side: "defense", path: [[0, 36, 13], [1.5, 37, 16], [4.5, 38, 17]] },
  ];
  const VERSIONS = {
    A: {
      hero: [...ROUTE, [4.5, 9.4, 29]],
      cb: [[0, 7.6, 6.5], [0.6, 7.8, 7], [1.4, 8.4, 10.5], [2.2, 9.6, 15.6], [3.0, 10.6, 21.4], [3.4, 11, 23.4], [4.5, 10.4, 27.4]],
      result: "CATCH · 26 YDS DOWNFIELD",
      caught: true,
    },
    B: {
      hero: [...ROUTE, [4.5, 9.0, 27.6]],
      cb: [[0, 7.6, 6.5], [0.6, 7.8, 7], [1.4, 8.6, 11], [2.2, 9.3, 17.2], [3.0, 9.9, 23.2], [3.4, 10.1, 25.6], [4.5, 9.9, 27.2]],
      result: "INCOMPLETE",
      caught: false,
    },
  };
  const mix = (a, b, u) => a + (b - a) * u;

  function build(key) {
    const v = VERSIONS[key];
    const roster = [
      { label: "QB", side: "offense", qb: true, path: [[0, C, -5], [0.8, C, -7], [1.9, C - 0.3, -7.6], [4.5, C - 0.4, -7.4]] },
      { label: key, side: "offense", hero: true, path: v.hero },
      { label: "CB", side: "defense", cover: true, path: v.cb },
      ...OFFENSE,
      ...DEFENSE,
    ];
    const play = S.sampleRoster(roster, PLAY_SECONDS, key === "A" ? 41 : 42);
    const [qb, hero, cb] = play;
    const release = S.positionAt(qb, THROW);
    const catchPoint = S.positionAt(hero, CATCH);
    const arrival = v.caught ? catchPoint : { x: catchPoint.x - 0.6, y: catchPoint.y + 1.8 };
    const ballAt = (s) => {
      if (s < THROW) {
        const q = S.positionAt(qb, s);
        return { x: q.x + 0.6, y: q.y + 0.4, h: 0.15 };
      }
      if (s < CATCH) {
        const u = (s - THROW) / (CATCH - THROW);
        return { x: mix(release.x, arrival.x, u), y: mix(release.y, arrival.y, u), h: 0.15 + 4 * u * (1 - u) };
      }
      if (v.caught) {
        const q = S.positionAt(hero, s);
        return { x: q.x + 0.4, y: q.y + 0.4, h: 0.1 };
      }
      const u = Math.min(1, (s - CATCH) / 0.25);
      return { x: arrival.x - 0.2 * u, y: arrival.y + 1.0 * u, h: 0.15 * (1 - u) };
    };
    return { ...v, play, hero, cb, ballAt, THROW, CATCH };
  }

  global.Reconstruction = { PLAY_SECONDS, A: build("A"), B: build("B") };
})(window);
