// The 36-second feature cut: the real 2025 Combine class, two anonymized rookie edge rushers, and the Big Data Bowl 2027 question.
(function (global) {
  "use strict";

  const D = global.Draw;
  const K = global.ClassData;
  const C = global.FeatureCombine;
  const S = global.FeatureSplit;
  const DURATION = 36;
  const GAP = (K.players.B.forty - K.players.A.forty).toFixed(1);

  const HEADLINES = [
    [0, 3.0, ["Fast in shorts.", "Fast on Sundays?"]],
    [3.0, 9.4, [`${K.count} players ran`, `the ${K.season} 40.`]],
    [9.4, 19.5, ["Two real rookies.", "Two real sacks."]],
    [19.5, 23.4, ["Faster 40.", "Fewer sacks."]],
    [23.4, 29.5, ["What links the", "combine to Sundays?"]],
  ];
  const CAPTIONS = [
    [0.0, 2.9, "Fast in shorts. Fast on Sundays?"],
    [3.0, 5.9, `${K.count} players ran the 40 at the ${K.season} Combine.`],
    [6.0, 9.3, "Two of them: rookie edge rushers. Names withheld."],
    [9.4, 11.9, "Here is one real sack from each,"],
    [12.0, 14.9, "redrawn as dots."],
    [15.0, 16.9, "A: second and 9, down for minus 6."],
    [17.0, 19.4, "B: third and 5, a split sack for minus 10."],
    [19.5, 21.4, "Season one: the faster 40 had fewer sacks."],
    [21.5, 23.3, "Two players, unequal snaps. n = 2."],
    [23.4, 26.2, "Big Data Bowl 2027 asks:"],
    [26.3, 29.4, "what in the combine really predicts Sundays?"],
    [29.5, 32.5, "Find the link at our workshop."],
    [32.6, 35.9, "Big Data Bowl 2027. Register on Luma."],
  ];
  const sourceFor = (index) => (index === 11 ? C.marker("A") : index === 33 ? C.marker("B") : C.DOTS[(index * 37 + 5) % C.DOTS.length]);

  function fitText(ctx, value, x, y, maxWidth, options) {
    ctx.save();
    ctx.font = `${options.weight} ${options.size}px ${D.FONT}`;
    const width = ctx.measureText(value).width;
    ctx.restore();
    D.text(ctx, value, x, y, { ...options, size: width > maxWidth ? Math.floor((options.size * maxWidth) / width) : options.size });
  }

  function markers(ctx, t) {
    const alpha = D.progress(t, 6.0, 6.5) * (1 - D.progress(t, 9.4, 9.6));
    if (alpha <= 0) return;
    ["A", "B"].forEach((key) => {
      const m = C.marker(key), p = K.players[key];
      const color = key === "A" ? D.COLORS.hero : D.COLORS.offense;
      D.dot(ctx, m.x, m.y, { radius: 18, color, label: key, ring: 30, alpha });
      ctx.save();
      ctx.globalAlpha = alpha;
      const up = key === "A" ? -1 : 1;
      D.pill(ctx, `${p.label} · ${p.position} · 40 ${p.forty.toFixed(1)} s`, key === "A" ? 110 : 930, m.y + up * 210 + 10, { size: 24, color, align: key === "A" ? "left" : "right" });
      ctx.strokeStyle = color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(m.x, m.y + up * 32);
      ctx.lineTo(m.x, m.y + up * 180);
      ctx.stroke();
      ctx.restore();
    });
  }

  function morph(ctx, t) {
    if (t < 9.3 || t > 11.1) return;
    S.targets.forEach((target, index) => {
      const from = sourceFor(index);
      const fly = D.progress(t, 9.4 + (index % 22) * 0.03, 10.6 + (index % 22) * 0.03);
      D.dot(ctx, D.mix(from.x, target.x, fly), D.mix(from.y, target.y, fly), {
        radius: D.mix(target.hero ? 18 : 7, target.radius, fly),
        color: target.hero ? (target.key === "A" ? D.COLORS.hero : D.COLORS.offense) : fly < 0.5 ? D.COLORS.offense : target.color,
      });
    });
  }

  function question(ctx, t) {
    const alpha = D.progress(t, 23.4, 24.0) * (1 - D.progress(t, 29.1, 29.5));
    if (alpha <= 0) return;
    const draw = D.progress(t, 23.8, 25.1);
    ctx.save();
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, 330, 600, 420, 110, 22);
    ctx.fillStyle = D.COLORS.panel;
    ctx.fill();
    ctx.strokeStyle = D.COLORS.hero;
    ctx.lineWidth = 4;
    ctx.stroke();
    D.text(ctx, "COMBINE 40 GAP", 540, 640, { size: 22, weight: 800, color: D.COLORS.muted, align: "center" });
    D.text(ctx, `≈ ${GAP} s`, 540, 692, { size: 48, weight: 900, color: D.COLORS.hero, align: "center", font: D.MONO });
    ctx.setLineDash([14, 12]);
    [270, 810].forEach((x) => {
      ctx.beginPath();
      ctx.moveTo(540, 710);
      ctx.lineTo(D.mix(540, x, draw), D.mix(710, 940, draw));
      ctx.stroke();
      if (draw > 0.9) D.text(ctx, "?", x, 1010, { size: 90, weight: 900, color: D.COLORS.hero, align: "center" });
    });
    ctx.setLineDash([]);
    const quote = D.progress(t, 24.6, 25.2);
    D.roundedRect(ctx, 70, 1080, 860, 250, 24);
    ctx.fillStyle = `rgba(2, 7, 13, ${0.92 * quote})`;
    ctx.fill();
    K.question.forEach((line, row) => D.text(ctx, line, 100, 1140 + row * 52, { size: 36, weight: 800, alpha: quote }));
    D.text(ctx, `— ${K.questionSource}`, 100, 1300, { size: 24, weight: 700, color: D.COLORS.offense, alpha: quote });
    ctx.restore();
  }

  function seasonStats(ctx, t) {
    const alpha = D.progress(t, 19.5, 20.0) * (1 - D.progress(t, 23.2, 23.6));
    if (alpha <= 0) return;
    ctx.fillStyle = `rgba(6, 17, 29, ${0.82 * alpha})`;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    ctx.save();
    ctx.globalAlpha = alpha;
    ["A", "B"].forEach((key, row) => {
      const p = K.players[key], y = 600 + row * 230, color = key === "A" ? D.COLORS.hero : D.COLORS.offense;
      D.roundedRect(ctx, 70, y, 860, 200, 28);
      ctx.fillStyle = D.COLORS.panel;
      ctx.fill();
      ctx.strokeStyle = color;
      ctx.lineWidth = 3;
      ctx.stroke();
      D.text(ctx, `${p.label} · 40 ${p.forty.toFixed(1)} s`, 110, y + 56, { size: 30, weight: 900, color });
      D.text(ctx, p.sacks, 110, y + 166, { size: 100, weight: 900, font: D.MONO });
      D.text(ctx, "sacks", 190, y + 166, { size: 36, weight: 800, color: D.COLORS.muted });
      D.text(ctx, p.hits, 520, y + 166, { size: 100, weight: 900, font: D.MONO });
      D.text(ctx, "QB hits", 600, y + 166, { size: 36, weight: 800, color: D.COLORS.muted });
    });
    D.text(ctx, `${K.season} regular season · nflverse play-by-play`, 70, 1100, { size: 24, weight: 600, color: D.COLORS.muted });
    D.pill(ctx, "n = 2 players", 70, 1190, { size: 32, color: D.COLORS.caution });
    D.pill(ctx, "UNEQUAL SNAPS", 360, 1190, { size: 32, color: D.COLORS.caution });
    D.pill(ctx, "EXPLORATORY", 70, 1280, { size: 32, color: D.COLORS.caution });
    D.text(ctx, `Every ${K.season} 40: n = ${K.count}`, 400, 1280, { size: 32, weight: 800 });
    ctx.restore();
  }

  function header(ctx, t) {
    const shade = ctx.createLinearGradient(0, 0, 0, 540);
    shade.addColorStop(0, "rgba(6, 17, 29, 0.96)");
    shade.addColorStop(0.85, "rgba(6, 17, 29, 0.88)");
    shade.addColorStop(1, "rgba(6, 17, 29, 0)");
    ctx.fillStyle = shade;
    ctx.fillRect(0, 0, D.WIDTH, 540);
    if (t >= 29.5) return;
    D.text(ctx, "BIG DATA BOWL 2027 · WORKSHOP", 70, 262, { size: 30, weight: 800, color: D.COLORS.offense });
    const tag = t < 9.4 ? ["REAL DATA", D.COLORS.offense] : t < 19.5 ? ["DRAWN DOTS", D.COLORS.hero] : ["EXPLORATORY", D.COLORS.hero];
    D.pill(ctx, tag[0], 930, 264, { size: 24, align: "right", color: tag[1] });
    HEADLINES.forEach(([start, end, lines]) => {
      const alpha = (start === 0 ? 1 : D.progress(t, start, start + 0.35)) * (1 - D.progress(t, end - 0.2, end + 0.15));
      if (alpha <= 0) return;
      lines.forEach((line, row) => fitText(ctx, line, 70, 356 + row * 94 + (1 - alpha) * 24, 860, { size: 86, weight: 900, color: row === 1 ? D.COLORS.hero : D.COLORS.ink, alpha }));
    });
  }

  function captions(ctx, t) {
    const cue = CAPTIONS.find(([start, end]) => t >= start && t < end);
    if (!cue) return;
    const [start, end, words] = cue;
    const alpha = Math.min(start === 0 ? 1 : D.clamp((t - start) / 0.12), D.clamp((end - t) / 0.12));
    ctx.save();
    ctx.font = `800 46px ${D.FONT}`;
    const size = Math.min(46, Math.floor((46 * 780) / ctx.measureText(words).width));
    ctx.font = `800 ${size}px ${D.FONT}`;
    const width = ctx.measureText(words).width + 64;
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, 465 - width / 2, 1408, width, 84, 20);
    ctx.fillStyle = "rgba(0, 0, 0, 0.8)";
    ctx.fill();
    ctx.restore();
    D.text(ctx, words, 465, 1462, { size, weight: 800, align: "center", alpha });
  }

  function callToAction(ctx, t, lumaLabel) {
    const dim = D.progress(t, 29.3, 29.9);
    if (dim <= 0) return;
    ctx.fillStyle = `rgba(6, 17, 29, ${0.92 * dim})`;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    const rise = D.progress(t, 29.5, 30.2);
    const y = 280 + (1 - rise) * 80;
    ctx.save();
    ctx.globalAlpha = rise;
    D.text(ctx, "BIG DATA BOWL 2027", 70, y + 40, { size: 40, weight: 800, color: D.COLORS.offense });
    D.text(ctx, "Workshop", 70, y + 150, { size: 120, weight: 900 });
    D.text(ctx, "RenderATL × Cognition", 70, y + 220, { size: 40, weight: 700, color: D.COLORS.muted });
    ["Map the combine data", "Measure one drill", "Link it to Sundays, with n"].forEach((item, row) => {
      const a = D.progress(t, 30.1 + row * 0.25, 30.5 + row * 0.25);
      D.dot(ctx, 92, y + 323 + row * 82, { radius: 12, color: [D.COLORS.offense, D.COLORS.defense, D.COLORS.hero][row], alpha: a });
      D.text(ctx, item, 126, y + 338 + row * 82, { size: 46, weight: 800, alpha: a });
    });
    const button = D.progress(t, 31.0, 31.5);
    const pulse = 1 + 0.025 * Math.sin((t - 31.5) * 6) * D.clamp(t - 31.5);
    ctx.save();
    ctx.globalAlpha = rise * button;
    ctx.translate(70, y + 640);
    ctx.scale(pulse, pulse);
    D.roundedRect(ctx, 0, 0, 860, 130, 65);
    ctx.fillStyle = D.COLORS.hero;
    ctx.fill();
    D.text(ctx, "REGISTER ON LUMA", 430, 84, { size: 54, weight: 900, color: "#06111d", align: "center" });
    ctx.restore();
    D.text(ctx, lumaLabel, 500, y + 830, { size: 36, weight: 700, align: "center", alpha: button });
    [`${K.attribution}.`, "Players anonymized. Dots are drawn, not tracking data.", "Workshop results are exploratory."].forEach((line, row) =>
      D.text(ctx, line, 500, y + 920 + row * 40, { size: 26, weight: 600, color: D.COLORS.muted, align: "center" }));
    ctx.restore();
  }

  function renderAt(ctx, seconds, options = {}) {
    const t = D.clamp(seconds, 0, DURATION);
    ctx.save();
    ctx.fillStyle = D.COLORS.night;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    S.render(ctx, t);
    C.race(ctx, t);
    C.chart(ctx, t);
    markers(ctx, t);
    morph(ctx, t);
    question(ctx, t);
    seasonStats(ctx, t);
    header(ctx, t);
    callToAction(ctx, t, options.lumaLabel || "Link in post");
    captions(ctx, t);
    ctx.restore();
  }

  global.Feature = { DURATION, CAPTIONS, renderAt };
})(window);
