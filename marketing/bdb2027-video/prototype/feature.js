// The 36-second feature cut: a public 40 time, a reconstructed public play, and the Big Data Bowl 2027 question.
(function (global) {
  "use strict";

  const D = global.Draw;
  const R = global.Reconstruction;
  const F = global.PublicFacts;
  const K = global.FeatureCombine;
  const DURATION = 36;
  const SHIFT = -120;
  const PLAY_WINDOW = [12.3, 18.3];
  const FIELD = { yardsToGoal: F.play.yardsToGoal, firstDown: F.play.firstDown };

  const HEADLINES = [
    [0, 7.0, ["Fast in shorts.", "Fast on Sundays?"]],
    [7.0, 10.0, ["Combine sensors", "track every step."]],
    [10.0, 19.5, ["Week 10, 2025.", "3rd & 13."]],
    [19.5, 25.0, ["What links the", "combine to Sundays?"]],
    [25.0, 29.5, ["One player", "is n = 1."]],
  ];
  const CAPTIONS = [
    [0.0, 2.9, "Fast in shorts. Fast on Sundays?"],
    [3.0, 4.9, "James Pearce Jr. ran a 4.47"],
    [4.9, 6.9, "at the 2025 NFL Combine."],
    [7.0, 9.9, "Now combine sensors track every step."],
    [10.0, 12.2, "Week 10, 2025. Third and 13."],
    [12.3, 15.3, "Pearce bends the edge,"],
    [15.4, 16.8, "strips the ball,"],
    [16.9, 18.6, "and Atlanta takes it away."],
    [19.5, 22.1, "Big Data Bowl 2027 asks:"],
    [22.2, 24.9, "what in the combine predicts this?"],
    [25.0, 27.1, "But one player is a sample of one."],
    [27.2, 29.4, "You need the whole draft class."],
    [29.5, 32.5, "Find the link at our workshop."],
    [32.6, 35.9, "Big Data Bowl 2027. Register on Luma."],
  ];

  const colorFor = (p) => (p.hero ? D.COLORS.hero : p.side === "offense" ? D.COLORS.offense : D.COLORS.defense);
  const radiusFor = (p) => (p.hero ? 22 : p.label === "11" || p.label === "17" ? 18 : 15);
  const labelFor = (p) => (p.hero || p.label === "11" || p.label === "17" ? p.label : "");
  const playSecondsAt = (t) => D.clamp((t - PLAY_WINDOW[0]) / (PLAY_WINDOW[1] - PLAY_WINDOW[0])) * R.PLAY_SECONDS;
  const pixel = (point) => { const p = D.toPixels(point); return { x: p.x, y: p.y + SHIFT }; };
  const at = (player, s) => global.SyntheticData.positionAt(player, s);
  const target = (index) => ({ ...pixel(at(R.play[index], 0)), color: colorFor(R.play[index]), radius: radiusFor(R.play[index]) });

  function fitText(ctx, value, x, y, maxWidth, options) {
    ctx.save();
    ctx.font = `${options.weight} ${options.size}px ${D.FONT}`;
    const width = ctx.measureText(value).width;
    ctx.restore();
    D.text(ctx, value, x, y, { ...options, size: width > maxWidth ? Math.floor((options.size * maxWidth) / width) : options.size });
  }

  function ballPoint(s) {
    if (s < R.STRIP_SECONDS) return at(R.quarterback, s);
    if (s < R.RECOVERY_SECONDS) return at(R.looseBall, s);
    return at(R.recoverer, s);
  }

  function play(ctx, t) {
    if (t < 10.9) return;
    const s = playSecondsAt(t);
    const dim = 1 - 0.55 * D.progress(t, 19.3, 19.9);
    ctx.save();
    ctx.globalAlpha = dim;
    R.play.forEach((p) => D.trail(ctx, p, s, colorFor(p), p.hero));
    R.play.forEach((p, index) => {
      if (D.progress(t, 9.6 + index * 0.04, 11.0 + index * 0.04) < 1) return;
      const q = pixel(at(p, s));
      D.dot(ctx, q.x, q.y, { radius: radiusFor(p), color: colorFor(p), label: labelFor(p), ring: p.hero ? 34 : 0 });
    });
    const b = pixel(ballPoint(s));
    const loose = s >= R.STRIP_SECONDS && s < R.RECOVERY_SECONDS;
    ctx.translate(b.x + (loose ? 0 : 14), b.y - (loose ? 0 : 14));
    ctx.rotate(loose ? s * 9 : -0.6);
    ctx.fillStyle = "#b8743a";
    ctx.strokeStyle = "#fff6e8";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(0, 0, 12, 7.5, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  function events(ctx, t) {
    const s = playSecondsAt(t);
    const out = 1 - D.progress(t, 19.3, 19.7);
    const pop = (label, when, point, dx, dy, color) => {
      const alpha = D.progress(s, when, when + 0.25) * out;
      if (alpha <= 0) return;
      const p = pixel(point);
      ctx.save();
      ctx.globalAlpha = alpha;
      D.pill(ctx, label, p.x + dx, p.y + dy, { size: 28, color });
      ctx.restore();
    };
    pop(`SACK  ${F.play.sackYards} YDS`, R.STRIP_SECONDS, at(R.quarterback, R.STRIP_SECONDS), -330, -30, D.COLORS.hero);
    pop("FORCED FUMBLE", R.STRIP_SECONDS + 0.25, at(R.quarterback, R.STRIP_SECONDS), -330, 30, D.COLORS.hero);
    pop(`ATL RECOVERS · #${F.play.recoveredBy}`, R.RECOVERY_SECONDS, at(R.recoverer, R.RECOVERY_SECONDS), 40, 10, D.COLORS.defense);
    const epa = D.progress(t, 18.4, 18.8) * out;
    if (epa > 0) D.pill(ctx, `PLAY EPA (IND)  ${F.play.epa.toFixed(2)}`, 110, 1340, { size: 26, color: D.COLORS.offense });
  }

  function readout(ctx, t) {
    const show = D.progress(t, 11.6, 12.2) * (1 - D.progress(t, 19.3, 19.7));
    if (show <= 0) return;
    const p = pixel(at(R.hero, playSecondsAt(t)));
    const box = { x: 600, y: 960, w: 330, h: 196 };
    ctx.save();
    ctx.globalAlpha = show;
    ctx.strokeStyle = D.COLORS.hero;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(p.x + 26, p.y - 10);
    ctx.lineTo(box.x, box.y + 60);
    ctx.stroke();
    D.roundedRect(ctx, box.x, box.y, box.w, box.h, 22);
    ctx.fillStyle = D.COLORS.panel;
    ctx.fill();
    ctx.stroke();
    D.text(ctx, `#${F.player.jersey} ${F.player.position} · ATL`, box.x + 22, box.y + 40, { size: 22, weight: 800, color: D.COLORS.hero });
    D.text(ctx, F.player.shortName, box.x + 22, box.y + 84, { size: 34, weight: 900 });
    D.text(ctx, `COMBINE 40  ${F.player.forty.toFixed(2)} s`, box.x + 22, box.y + 126, { size: 24, weight: 800, font: D.MONO });
    D.text(ctx, "path: reconstruction", box.x + 22, box.y + 168, { size: 22, weight: 600, color: D.COLORS.muted });
    ctx.restore();
  }

  function scorebug(ctx, t) {
    const alpha = D.progress(t, 10.4, 10.9) * (1 - D.progress(t, 19.3, 19.7));
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, 70, 520, 860, 64, 18);
    ctx.fillStyle = "rgba(2, 7, 13, 0.88)";
    ctx.fill();
    ctx.strokeStyle = D.COLORS.line;
    ctx.lineWidth = 2;
    ctx.stroke();
    D.text(ctx, F.play.label, 94, 562, { size: 24, weight: 800, font: D.MONO });
    D.text(ctx, `${F.play.clock} · ${F.play.situation}`, 906, 562, { size: 24, weight: 800, color: D.COLORS.hero, align: "right", font: D.MONO });
    D.text(ctx, "Illustrative reconstruction from public play-by-play · not tracking data", 465, 1384, { size: 20, weight: 700, color: D.COLORS.ink, align: "center" });
    ctx.restore();
  }

  function question(ctx, t) {
    const alpha = D.progress(t, 19.5, 20.1) * (1 - D.progress(t, 24.8, 25.2));
    if (alpha <= 0) return;
    const chip = { x: 110, y: 640 };
    const sack = pixel(at(R.quarterback, R.STRIP_SECONDS));
    const draw = D.progress(t, 19.9, 21.4);
    ctx.save();
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, chip.x, chip.y, 300, 120, 22);
    ctx.fillStyle = D.COLORS.panel;
    ctx.fill();
    ctx.strokeStyle = D.COLORS.hero;
    ctx.lineWidth = 4;
    ctx.stroke();
    D.text(ctx, "COMBINE 40", chip.x + 24, chip.y + 40, { size: 22, weight: 800, color: D.COLORS.muted });
    D.text(ctx, "4.47 s", chip.x + 24, chip.y + 98, { size: 50, weight: 900, color: D.COLORS.hero, font: D.MONO });
    const start = { x: chip.x + 150, y: chip.y + 120 }, bend = { x: 760, y: 860 };
    const curve = (u) => ({ x: (1 - u) ** 2 * start.x + 2 * (1 - u) * u * bend.x + u ** 2 * sack.x, y: (1 - u) ** 2 * start.y + 2 * (1 - u) * u * bend.y + u ** 2 * sack.y });
    ctx.setLineDash([14, 12]);
    ctx.beginPath();
    for (let u = 0; u <= draw; u += 0.02) { const c = curve(u); if (u === 0) ctx.moveTo(c.x, c.y); else ctx.lineTo(c.x, c.y); }
    ctx.stroke();
    ctx.setLineDash([]);
    const mid = curve(0.5);
    if (draw > 0.5) D.text(ctx, "?", mid.x - 50, mid.y + 20, { size: 90, weight: 900, color: D.COLORS.hero });
    const quote = D.progress(t, 21.0, 21.6);
    D.roundedRect(ctx, 70, 1100, 860, 250, 24);
    ctx.fillStyle = `rgba(2, 7, 13, ${0.9 * quote})`;
    ctx.fill();
    F.question.forEach((line, row) => D.text(ctx, line, 100, 1160 + row * 52, { size: 36, weight: 800, alpha: quote }));
    D.text(ctx, `— ${F.questionSource}`, 100, 1320, { size: 24, weight: 700, color: D.COLORS.offense, alpha: quote });
    ctx.restore();
  }

  function sampleSize(ctx, t) {
    const alpha = D.progress(t, 25.0, 25.5) * (1 - D.progress(t, 29.3, 29.7));
    if (alpha <= 0) return;
    ctx.fillStyle = `rgba(6, 17, 29, ${0.75 * alpha})`;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    ctx.save();
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, 110, 640, 820, 330, 28);
    ctx.fillStyle = D.COLORS.panel;
    ctx.fill();
    ctx.strokeStyle = D.COLORS.line;
    ctx.lineWidth = 3;
    ctx.stroke();
    D.text(ctx, `${F.player.shortName} · ${F.season.label}`, 150, 710, { size: 28, weight: 800, color: D.COLORS.muted });
    D.text(ctx, F.season.sacks, 150, 860, { size: 150, weight: 900, color: D.COLORS.hero, font: D.MONO });
    D.text(ctx, "sacks", 520, 860, { size: 60, weight: 800 });
    D.text(ctx, `Source: ${F.season.source}, CC BY 4.0`, 150, 928, { size: 24, weight: 600, color: D.COLORS.muted });
    D.pill(ctx, "n = 1 player", 110, 1070, { size: 34, color: D.COLORS.caution });
    D.pill(ctx, "EXPLORATORY", 420, 1070, { size: 34, color: D.COLORS.caution });
    D.text(ctx, "A pattern needs the whole class,", 110, 1180, { size: 40, weight: 800 });
    D.text(ctx, "a sample size, and uncertainty.", 110, 1232, { size: 40, weight: 800 });
    ctx.restore();
  }

  function header(ctx, t) {
    const shade = ctx.createLinearGradient(0, 0, 0, 520);
    shade.addColorStop(0, "rgba(6, 17, 29, 0.96)");
    shade.addColorStop(0.8, "rgba(6, 17, 29, 0.85)");
    shade.addColorStop(1, "rgba(6, 17, 29, 0)");
    ctx.fillStyle = shade;
    ctx.fillRect(0, 0, D.WIDTH, 520);
    if (t >= 29.5) return;
    D.text(ctx, "BIG DATA BOWL 2027 · WORKSHOP", 70, 262, { size: 30, weight: 800, color: D.COLORS.offense });
    const tag = t < 10 ? ["PUBLIC DATA", D.COLORS.offense] : t < 19.5 ? ["RECONSTRUCTION", D.COLORS.hero] : ["EXPLORATORY", D.COLORS.hero];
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
    ctx.fillStyle = `rgba(6, 17, 29, ${0.9 * dim})`;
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
    [F.attribution + ".", "Dots: illustrative reconstruction, not tracking data.", "Workshop results are exploratory."].forEach((line, row) =>
      D.text(ctx, line, 500, y + 920 + row * 40, { size: 26, weight: 600, color: D.COLORS.muted, align: "center" }));
    ctx.restore();
  }

  function renderAt(ctx, seconds, options = {}) {
    const t = D.clamp(seconds, 0, DURATION);
    ctx.save();
    ctx.fillStyle = D.COLORS.night;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    ctx.save();
    ctx.translate(0, SHIFT);
    D.field(ctx, D.progress(t, 9.8, 11.0) * (1 - 0.5 * D.progress(t, 19.3, 19.9)), D.progress(t, 10.0, 11.5), FIELD);
    ctx.restore();
    K.hook(ctx, t);
    K.cards(ctx, t);
    K.sensor(ctx, t);
    K.samples(ctx, t, target);
    play(ctx, t);
    events(ctx, t);
    readout(ctx, t);
    scorebug(ctx, t);
    question(ctx, t);
    sampleSize(ctx, t);
    header(ctx, t);
    callToAction(ctx, t, options.lumaLabel || "Link in post");
    captions(ctx, t);
    ctx.restore();
  }

  global.Feature = { DURATION, CAPTIONS, renderAt };
})(window);
