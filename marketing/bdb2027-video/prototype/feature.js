// The 36-second feature cut: two anonymized receivers with matched Combine measurables, their deep catch rates, and the Big Data Bowl 2027 question.
(function (global) {
  "use strict";

  const D = global.Draw;
  const K = global.ClassData;
  const C = global.FeatureCombine;
  const S = global.FeatureSplit;
  const DURATION = 36;
  const HEADLINES = [
    [0, 3.2, ["Same forty.", "Same size."]],
    [3.2, 9.2, ["Two real receivers.", "Names withheld."]],
    [9.2, 19.2, ["Thrown deep as often.", "Caught 52% vs 37%."]],
    [19.2, 24.4, ["Their QBs hit 36–37% deep", "to everyone else."]],
    [24.4, 29.5, ["So what are", "we missing?"]],
  ];
  const CAPTIONS = [
    [0.0, 3.1, "These two ran the same forty at the same size."],
    [3.2, 6.1, "Both are real NFL receivers, names withheld."],
    [6.2, 9.1, "On paper, the Combine can't tell them apart."],
    [9.2, 12.0, "Both get thrown deep about as often."],
    [12.1, 15.4, "Player A caught 79 of 153 deep balls, 52 percent."],
    [15.5, 19.1, "Player B caught 23 of 63, 37 percent."],
    [19.2, 20.9, "Their quarterbacks hit about 36 percent"],
    [21.0, 22.6, "of deep throws to everyone else."],
    [22.7, 24.3, "B matches that. A beats it by 15 points."],
    [24.4, 27.2, "The Combine and the quarterbacks don't explain the gap."],
    [27.3, 29.4, "So what are we missing?"],
    [29.5, 32.5, "Big Data Bowl 2027 hands you the Combine sensor data."],
    [32.6, 35.9, "Come work on it at our workshop. Register on Luma."],
  ];

  function fitText(ctx, value, x, y, maxWidth, options) {
    ctx.save();
    ctx.font = `${options.weight} ${options.size}px ${D.FONT}`;
    const width = ctx.measureText(value).width;
    ctx.restore();
    D.text(ctx, value, x, y, { ...options, size: width > maxWidth ? Math.floor((options.size * maxWidth) / width) : options.size });
  }

  function morph(ctx, t) {
    if (t < 9.0 || t > 10.6) return;
    const u = D.progress(t, 9.0, 10.4);
    ["A", "B"].forEach((key) => {
      const from = C.badge(key), to = S.heroStart(key);
      D.dot(ctx, D.mix(from.x, to.x, u), D.mix(from.y, to.y, u), { radius: D.mix(22, 15, u), color: K.colors[key], label: key, ring: D.mix(34, 24, u) });
    });
  }

  function quarterbacks(ctx, t) {
    const alpha = D.progress(t, 19.2, 19.7) * (1 - D.progress(t, 24.2, 24.6));
    if (alpha <= 0) return;
    ctx.fillStyle = `rgba(6, 17, 29, ${0.82 * alpha})`;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    ctx.save();
    ctx.globalAlpha = alpha;
    ["A", "B"].forEach((key, row) => {
      const p = K.players[key], y = 600 + row * 290, color = K.colors[key];
      D.roundedRect(ctx, 70, y, 940, 260, 28);
      ctx.fillStyle = D.COLORS.panel;
      ctx.fill();
      ctx.strokeStyle = color;
      ctx.lineWidth = 3;
      ctx.stroke();
      D.text(ctx, p.label, 110, y + 52, { size: 30, weight: 900, color });
      const edge = p.rate - p.qbRate;
      D.text(ctx, `${edge >= 0 ? "+" : ""}${edge} PTS`, 970, y + 52, { size: 34, weight: 900, color, align: "right", font: D.MONO, alpha: D.progress(t, 21.6, 22.2) });
      [["HIS QBs, DEEP, TO OTHER TARGETS", p.qbRate, "rgba(226, 236, 231, 0.55)"], ["HIM", p.rate, color]].forEach(([label, value, fill], i) => {
        const by = y + 104 + i * 80;
        const grow = D.progress(t, 19.6 + row * 0.6 + i * 0.4, 20.4 + row * 0.6 + i * 0.4);
        D.text(ctx, label, 110, by, { size: 22, weight: 800, color: D.COLORS.muted });
        ctx.fillStyle = fill;
        ctx.fillRect(110, by + 14, ((640 * value) / 60) * grow, 30);
        D.text(ctx, `${Math.round(value * grow)}%`, 970, by + 42, { size: 36, weight: 900, align: "right", font: D.MONO });
      });
    });
    const A = K.players.A, B = K.players.B;
    D.pill(ctx, `n = ${A.deep} and ${B.deep} deep targets`, 70, 1200, { size: 28, color: D.COLORS.caution });
    D.pill(ctx, "EXPLORATORY", 70, 1280, { size: 28, color: D.COLORS.caution });
    D.text(ctx, `95% range: A ${A.range} · B ${B.range}`, 340, 1282, { size: 26, weight: 800 });
    D.text(ctx, "QB baseline: same QB and season, 20+ air-yard passes to other targets", 70, 1350, { size: 22, weight: 600, color: D.COLORS.muted });
    ctx.restore();
  }

  function question(ctx, t) {
    const alpha = D.progress(t, 24.4, 24.9) * (1 - D.progress(t, 29.1, 29.5));
    if (alpha <= 0) return;
    ctx.fillStyle = `rgba(6, 17, 29, ${0.7 * alpha})`;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    ctx.save();
    ctx.globalAlpha = alpha;
    D.text(ctx, "40:   4.5  =  4.5", 540, 650, { size: 50, weight: 900, align: "center", font: D.MONO });
    D.text(ctx, "DEEP: 52%  ≠  37%", 540, 735, { size: 50, weight: 900, align: "center", font: D.MONO, color: D.COLORS.hero });
    const reveal = D.progress(t, 24.7, 26.7);
    for (let i = 0; i < 30; i += 1) {
      const u = i / 29;
      if (u > reveal) break;
      D.dot(ctx, 120 + u * 840, 1000 - Math.sin(u * Math.PI) * 140, { radius: 9, color: D.COLORS.offense, alpha: 0.35 + 0.65 * u });
    }
    D.text(ctx, "COMBINE SENSORS · 10 Hz · one dot every 0.1 s", 540, 1045, { size: 24, weight: 800, color: D.COLORS.muted, align: "center", alpha: reveal });
    const quote = D.progress(t, 26.4, 27.0);
    D.roundedRect(ctx, 70, 1090, 940, 250, 24);
    ctx.fillStyle = `rgba(2, 7, 13, ${0.92 * quote})`;
    ctx.fill();
    K.question.forEach((line, row) => D.text(ctx, line, 100, 1150 + row * 52, { size: 36, weight: 800, alpha: quote }));
    D.text(ctx, `— ${K.questionSource}`, 100, 1310, { size: 24, weight: 700, color: D.COLORS.offense, alpha: quote });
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
    const tag = t < 9.2 ? ["REAL COMBINE DATA", D.COLORS.offense] : t < 19.2 ? ["DRAWN DOTS", D.COLORS.hero] : ["EXPLORATORY", D.COLORS.hero];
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
    ["Map the combine data", "Measure one sensor movement", "Test it against game stats, with n"].forEach((item, row) => {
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
    C.cards(ctx, t);
    morph(ctx, t);
    quarterbacks(ctx, t);
    question(ctx, t);
    header(ctx, t);
    callToAction(ctx, t, options.lumaLabel || "Link in post");
    captions(ctx, t);
    ctx.restore();
  }

  global.Feature = { DURATION, CAPTIONS, renderAt };
})(window);
