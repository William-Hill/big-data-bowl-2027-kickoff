// Synthetic data for the marketing prototype.
// Every player, metric, and track below comes from a fixed seed and hand-drawn waypoints.
// Nothing here is read from, or copied out of, the Big Data Bowl competition files.
(function (global) {
  "use strict";

  const TRACKING_HZ = 10;
  const PLAY_SECONDS = 4.0;
  const FIELD_WIDTH_YARDS = 53.3;

  function seededRandom(seed) {
    let state = seed >>> 0;
    return function next() {
      state = (state + 0x6d2b79f5) | 0;
      let value = Math.imul(state ^ (state >>> 15), 1 | state);
      value = (value + Math.imul(value ^ (value >>> 7), 61 | value)) ^ value;
      return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
    };
  }

  function gaussian(random) {
    const u = Math.max(random(), 1e-9);
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * random());
  }

  function pearson(xs, ys) {
    const n = xs.length;
    const meanX = xs.reduce((a, b) => a + b, 0) / n;
    const meanY = ys.reduce((a, b) => a + b, 0) / n;
    let sxy = 0, sxx = 0, syy = 0;
    for (let i = 0; i < n; i += 1) {
      sxy += (xs[i] - meanX) * (ys[i] - meanY);
      sxx += (xs[i] - meanX) ** 2;
      syy += (ys[i] - meanY) ** 2;
    }
    return { r: sxy / Math.sqrt(sxx * syy), slope: sxy / sxx, meanX, meanY, sxx };
  }

  function fisherInterval(r, n) {
    const z = Math.atanh(r);
    const half = 1.96 / Math.sqrt(n - 3);
    return [Math.tanh(z - half), Math.tanh(z + half)];
  }

  // A small fictional cohort: one movement feature against one outcome, with a weak built-in link.
  function makeCohort(size, seed) {
    const random = seededRandom(seed);
    const players = [];
    for (let i = 0; i < size; i += 1) {
      const gain = 1.6 + 0.45 * gaussian(random);
      const outcome = 0.82 - 0.035 * (gain - 1.6) + 0.045 * gaussian(random);
      players.push({ id: i + 1, gain, outcome, forty: 4.62 + 0.11 * gaussian(random) });
    }
    const xs = players.map((p) => p.gain);
    const ys = players.map((p) => -p.outcome);
    const fit = pearson(xs, ys);
    const [low, high] = fisherInterval(fit.r, size);
    return { players, n: size, r: fit.r, ci: [low, high], fit };
  }

  // Waypoints are [seconds, x yards across, y yards past the line of scrimmage]. Offense moves toward +y.
  const C = FIELD_WIDTH_YARDS / 2;
  const QB_PATH = [[0, C, -5], [0.9, C, -7], [2.4, C + 0.3, -7.4], [4, C + 0.6, -7.6]];
  const ROSTER = [
    { label: "QB", side: "offense", path: QB_PATH },
    { label: "RB", side: "offense", path: [[0, C - 2.3, -5.2], [0.7, C - 4, -4.6], [1.6, C - 9, -2.2], [2.6, C - 12, 1.5], [4, C - 14, 4]] },
    { label: "LT", side: "offense", path: [[0, C - 4.6, -1.4], [0.6, C - 5.6, -2.6], [1.4, C - 6.1, -4.2], [4, C - 5.2, -5.2]] },
    { label: "LG", side: "offense", path: [[0, C - 2.3, -1.1], [0.8, C - 2.5, -2.4], [4, C - 2.3, -3.2]] },
    { label: "C", side: "offense", path: [[0, C, -1], [0.8, C - 0.2, -2.2], [4, C, -2.8]] },
    { label: "RG", side: "offense", path: [[0, C + 2.3, -1.1], [0.8, C + 2.5, -2.4], [4, C + 2.4, -3.0]] },
    { label: "RT", side: "offense", path: [[0, C + 4.6, -1.4], [0.6, C + 5.4, -2.5], [4, C + 5.9, -3.8]] },
    { label: "TE", side: "offense", path: [[0, C + 7, -1.4], [0.9, C + 7.4, 3.5], [1.6, C + 9.5, 5.5], [2.6, C + 15, 6.2], [4, C + 18, 6.5]] },
    { label: "X", side: "offense", path: [[0, 8, -1], [1, 8.4, 6], [2.2, 9.6, 16], [3.2, 10.6, 24], [4, 11.4, 30]] },
    { label: "Z", side: "offense", path: [[0, 46, -1.2], [1, 45.6, 5.5], [1.8, 45.2, 11], [2.6, 46.6, 13], [4, 49, 14]] },
    { label: "S", side: "offense", path: [[0, 40.5, -1], [0.7, 40.2, 3], [1.4, 36.6, 6.4], [2.4, 31, 9.4], [3.2, 27.6, 12.4], [4, 25.5, 16]] },
    { label: "07", side: "defense", hero: true, path: [[0, C - 7, 1.3], [0.6, C - 8, -1.8], [1.3, C - 8.2, -5.6], [1.9, C - 5, -8.2], [2.5, C - 1.2, -8.8], [3.2, C + 2.2, -9.6], [4, C + 4.2, -10]] },
    { label: "DT", side: "defense", path: [[0, C - 1.2, 1], [0.8, C - 1.6, -1], [4, C - 1.4, -2.2]] },
    { label: "DT", side: "defense", path: [[0, C + 1.6, 1], [0.8, C + 2, -1], [4, C + 2.1, -2.0]] },
    { label: "DE", side: "defense", path: [[0, C + 6, 1.2], [0.8, C + 6.7, -1.2], [1.6, C + 7, -3], [4, C + 5.2, -5]] },
    { label: "LB", side: "defense", path: [[0, C - 4, 5.5], [1, C - 6, 7.2], [2.4, C - 9, 6], [4, C - 11.5, 5.4]] },
    { label: "LB", side: "defense", path: [[0, C, 5.8], [1, C + 0.6, 8.4], [2.4, C + 1.6, 10.4], [4, C + 0.2, 13.5]] },
    { label: "LB", side: "defense", path: [[0, C + 4.6, 5.3], [1, C + 6, 7], [2.4, C + 9.5, 7.2], [4, C + 15, 7.4]] },
    { label: "CB", side: "defense", path: [[0, 8, 6], [1, 8.2, 8.4], [2, 9, 14], [3.2, 10, 21.5], [4, 10.8, 27]] },
    { label: "CB", side: "defense", path: [[0, 46, 6.5], [1, 45.8, 8.2], [1.8, 45.6, 10.4], [2.6, 46.6, 12.2], [4, 48.4, 13]] },
    { label: "FS", side: "defense", path: [[0, 18, 13], [1, 18.6, 15], [2.4, 21.5, 17.2], [4, 24.2, 18.6]] },
    { label: "SS", side: "defense", path: [[0, 36, 12.5], [1, 34.8, 13], [2.4, 30.4, 13.4], [4, 26.8, 15.4]] },
  ];

  function hermite(path, seconds) {
    const t = Math.min(Math.max(seconds, path[0][0]), path[path.length - 1][0]);
    let i = 0;
    while (i < path.length - 2 && t > path[i + 1][0]) i += 1;
    const p0 = path[Math.max(i - 1, 0)], p1 = path[i], p2 = path[i + 1], p3 = path[Math.min(i + 2, path.length - 1)];
    const span = p2[0] - p1[0];
    const u = span > 0 ? (t - p1[0]) / span : 0;
    const tangent = (a, b, axis) => ((b[axis] - a[axis]) / Math.max(b[0] - a[0], 1e-6)) * span;
    const startTangent = (axis) => (i === 0 ? 0 : tangent(p0, p2, axis));
    const h00 = 2 * u ** 3 - 3 * u ** 2 + 1, h10 = u ** 3 - 2 * u ** 2 + u, h01 = -2 * u ** 3 + 3 * u ** 2, h11 = u ** 3 - u ** 2;
    const axisValue = (axis) =>
      h00 * p1[axis] + h10 * startTangent(axis) + h01 * p2[axis] + h11 * tangent(p1, p3, axis);
    return { x: axisValue(1), y: axisValue(2) };
  }

  // Every player starts from rest at the snap. Sample each synthetic player at 10 Hz, like tracking data, with a small seeded wobble.
  function sampleRoster(roster, playSeconds, seed) {
    const random = seededRandom(seed);
    const frameCount = Math.round(playSeconds * TRACKING_HZ) + 1;
    return roster.map((player, index) => {
      const phase = random() * Math.PI * 2;
      const frames = [];
      for (let frame = 0; frame < frameCount; frame += 1) {
        const seconds = frame / TRACKING_HZ;
        const point = hermite(player.path, seconds);
        const wobble = 0.05 * Math.sin(phase + seconds * 5.3);
        frames.push({ x: point.x + wobble, y: point.y - wobble * 0.5 });
      }
      const speeds = frames.map((f, k) => {
        if (k === 0) return 0;
        const prev = frames[k - 1];
        return Math.hypot(f.x - prev.x, f.y - prev.y) * TRACKING_HZ;
      });
      return { index, label: player.label, side: player.side, hero: Boolean(player.hero), frames, speeds };
    });
  }

  const makePlay = (seed) => sampleRoster(ROSTER, PLAY_SECONDS, seed);

  function positionAt(player, seconds) {
    const exact = Math.min(Math.max(seconds, 0), (player.frames.length - 1) / TRACKING_HZ) * TRACKING_HZ;
    const k = Math.min(Math.floor(exact), player.frames.length - 2);
    const u = exact - k;
    const a = player.frames[k], b = player.frames[k + 1];
    return { x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u, speed: player.speeds[Math.min(k + 1, player.speeds.length - 1)] };
  }

  global.SyntheticData = {
    TRACKING_HZ,
    PLAY_SECONDS,
    FIELD_WIDTH_YARDS,
    cohort: makeCohort(42, 2027),
    play: makePlay(22),
    positionAt,
    sampleRoster,
  };
})(window);
