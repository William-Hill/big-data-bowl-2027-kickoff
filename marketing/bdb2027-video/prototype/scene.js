// The 18-second short-cut sequence. renderAt(seconds) is a pure function of time, so any frame can be captured.
(function (global) {
  "use strict";

  const D = global.Draw;
  const DATA = global.SyntheticData;
  const DURATION = 18;
  const PLAY_WINDOW = [8.0, 13.2];
  const HERO_INDEX = 11;
  const TURN_SECONDS = 1.3;
  const BURST_WINDOW = 1.0;

  const HEADLINES = [
    { start: 0, end: 3.0, lines: ["A 40 time is", "one number."] },
    { start: 3.0, end: 6.0, lines: ["Line up every player.", "Pattern, or noise?"] },
    { start: 6.0, end: 13.5, lines: ["Tracking shows", "the whole move."] },
  ];
  const CAPTIONS = [
    [0.0, 2.9, "A forty time is one number."],
    [3.0, 5.9, "Line up every player. Pattern, or noise?"],
    [6.0, 8.6, "Tracking data shows the whole move,"],
    [8.6, 10.6, "ten frames every second."],
    [10.7, 12.1, "At our workshop, measure one drill,"],
    [12.1, 13.4, "and report the sample size."],
    [13.6, 17.9, "Big Data Bowl 2027 workshop. Register on Luma."],
  ];

  const colorFor = (player) => (player.hero ? D.COLORS.hero : player.side === "offense" ? D.COLORS.offense : D.COLORS.defense);
  const radiusFor = (player) => (player.hero ? 21 : 16);
  const playSecondsAt = (t) => D.clamp((t - PLAY_WINDOW[0]) / (PLAY_WINDOW[1] - PLAY_WINDOW[0])) * DATA.PLAY_SECONDS;

  // Cohort dot i becomes play dot i; dot 11 is the highlighted synthetic rusher.
  function morphTarget(index) {
    const player = DATA.play[index];
    return { ...D.toPixels(DATA.positionAt(player, 0)), color: colorFor(player), radius: radiusFor(player) };
  }

  function smoothedSpeed(player, seconds) {
    let total = 0;
    for (const offset of [-0.2, -0.1, 0]) total += DATA.positionAt(player, Math.max(seconds + offset, 0.1)).speed;
    return total / 3;
  }

  function players(ctx, t) {
    if (t < 6.0) return;
    const playSeconds = playSecondsAt(t);
    const trailsAlpha = 1 - D.progress(t, 13.5, 14.2) * 0.6;
    ctx.save();
    ctx.globalAlpha = trailsAlpha;
    DATA.play.forEach((player) => D.trail(ctx, player, playSeconds, colorFor(player), player.hero));
    ctx.restore();
    DATA.play.forEach((player, index) => {
      const landed = D.progress(t, 6.0 + index * 0.035, 7.4 + index * 0.035);
      if (landed < 1) return;
      const p = D.toPixels(DATA.positionAt(player, playSeconds));
      const ring = player.hero && t > PLAY_WINDOW[0] - 0.4 ? 0.6 * D.YARD + 22 : 0;
      D.dot(ctx, p.x, p.y, { radius: radiusFor(player), color: colorFor(player), label: player.hero ? "07" : "", ring });
    });
  }

  // The ball stays with the QB, flies to the slot receiver, then travels with him.
  function ball(ctx, t) {
    if (t < 7.4) return;
    const seconds = playSecondsAt(t);
    const qb = DATA.play[0], slot = DATA.play[10];
    const release = 2.3, arrival = 3.1;
    const from = DATA.positionAt(qb, Math.min(seconds, release));
    const to = DATA.positionAt(slot, Math.max(seconds, arrival));
    const flight = D.clamp((seconds - release) / (arrival - release));
    const p = D.toPixels({ x: D.mix(from.x, to.x, flight), y: D.mix(from.y, to.y, flight) });
    const lift = 1 + 0.6 * Math.sin(Math.PI * flight);
    ctx.save();
    ctx.translate(p.x + 14, p.y - 14);
    ctx.rotate(-0.6);
    ctx.scale(lift, lift);
    ctx.fillStyle = "#b8743a";
    ctx.strokeStyle = "#fff6e8";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(0, 0, 11, 7, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  function sampleLabel(ctx, t) {
    const alpha = D.progress(t, 7.2, 7.7) * (1 - D.progress(t, 13.3, 13.7));
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    D.pill(ctx, `22 synthetic tracks · ${DATA.TRACKING_HZ} Hz`, 70, 560, { color: D.COLORS.offense, size: 26 });
    ctx.restore();
  }

  function heroReadout(ctx, t) {
    const show = D.progress(t, 7.6, 8.2) * (1 - D.progress(t, 13.4, 13.9));
    if (show <= 0) return;
    const hero = DATA.play[HERO_INDEX];
    const playSeconds = playSecondsAt(t);
    const p = D.toPixels(DATA.positionAt(hero, playSeconds));
    const box = { x: 590, y: 1150, w: 340, h: 236 };
    ctx.save();
    ctx.globalAlpha = show;
    ctx.strokeStyle = D.COLORS.hero;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(p.x + 24, p.y + 14);
    ctx.lineTo(box.x, box.y + 40);
    ctx.stroke();
    D.roundedRect(ctx, box.x, box.y, box.w, box.h, 22);
    ctx.fillStyle = D.COLORS.panel;
    ctx.fill();
    ctx.stroke();
    D.text(ctx, "#07 EDGE · SYNTHETIC", box.x + 24, box.y + 44, { size: 22, weight: 800, color: D.COLORS.hero });
    const speed = smoothedSpeed(hero, playSeconds);
    D.text(ctx, `${speed.toFixed(1)} yd/s`, box.x + 24, box.y + 108, { size: 52, weight: 900, font: D.MONO });
    if (playSeconds > TURN_SECONDS + 0.5) {
      let peak = 0;
      for (let s = TURN_SECONDS; s <= Math.min(playSeconds, TURN_SECONDS + BURST_WINDOW); s += 0.1) peak = Math.max(peak, smoothedSpeed(hero, s));
      const gain = peak - smoothedSpeed(hero, TURN_SECONDS);
      D.text(ctx, `after turn ${gain >= 0 ? "+" : ""}${gain.toFixed(1)} yd/s`, box.x + 24, box.y + 152, { size: 26, weight: 700, color: D.COLORS.ink });
    } else {
      D.text(ctx, "speed from 10 Hz dots", box.x + 24, box.y + 152, { size: 26, weight: 700, color: D.COLORS.muted });
    }
    D.text(ctx, "n = 1 rep · not a trend", box.x + 24, box.y + 192, { size: 24, weight: 700, color: D.COLORS.caution });
    D.text(ctx, "ring ±0.6 yd: illustrative", box.x + 24, box.y + 222, { size: 22, weight: 600, color: D.COLORS.muted });
    if (playSeconds >= TURN_SECONDS) {
      const turn = D.toPixels(DATA.positionAt(hero, TURN_SECONDS));
      const pop = D.progress(t, PLAY_WINDOW[0] + 1.9, PLAY_WINDOW[0] + 2.3);
      D.pill(ctx, "THE TURN", turn.x - 230 * pop, turn.y + 70, { size: 26 });
    }
    ctx.restore();
  }

  function header(ctx, t) {
    const shade = ctx.createLinearGradient(0, 0, 0, 560);
    shade.addColorStop(0, "rgba(6, 17, 29, 0.95)");
    shade.addColorStop(0.75, "rgba(6, 17, 29, 0.82)");
    shade.addColorStop(1, "rgba(6, 17, 29, 0)");
    ctx.fillStyle = shade;
    ctx.fillRect(0, 0, D.WIDTH, 560);
    D.text(ctx, "BIG DATA BOWL 2027 · WORKSHOP", 70, 262, { size: 30, weight: 800, color: D.COLORS.offense });
    D.pill(ctx, "SYNTHETIC DATA", 930, 264, { size: 24, align: "right" });
    HEADLINES.forEach((headline) => {
      const alpha = (headline.start === 0 ? 1 : D.progress(t, headline.start, headline.start + 0.35)) * (1 - D.progress(t, headline.end - 0.2, headline.end + 0.15));
      if (alpha <= 0) return;
      const rise = (1 - alpha) * 24;
      headline.lines.forEach((line, row) => {
        D.text(ctx, line, 70, 356 + row * 94 + rise, { size: 86, weight: 900, color: row === 1 ? D.COLORS.hero : D.COLORS.ink, alpha });
      });
    });
  }

  function captions(ctx, t) {
    const cue = CAPTIONS.find(([start, end]) => t >= start && t < end);
    if (!cue) return;
    const [start, end, words] = cue;
    const alpha = Math.min(start === 0 ? 1 : D.clamp((t - start) / 0.12), D.clamp((end - t) / 0.12));
    const centerX = 465;
    let size = 46;
    ctx.save();
    ctx.font = `800 ${size}px ${D.FONT}`;
    const natural = ctx.measureText(words).width;
    if (natural > 780) size = Math.floor((size * 780) / natural);
    ctx.font = `800 ${size}px ${D.FONT}`;
    const width = ctx.measureText(words).width + 64;
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, centerX - width / 2, 1398, width, 84, 20);
    ctx.fillStyle = "rgba(0, 0, 0, 0.78)";
    ctx.fill();
    ctx.restore();
    D.text(ctx, words, centerX, 1452, { size, weight: 800, align: "center", alpha });
  }

  function callToAction(ctx, t, lumaLabel) {
    const dim = D.progress(t, 13.4, 14.0);
    if (dim <= 0) return;
    ctx.fillStyle = `rgba(6, 17, 29, ${0.78 * dim})`;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    const rise = D.progress(t, 13.6, 14.3);
    const y = 300 + (1 - rise) * 80;
    ctx.save();
    ctx.globalAlpha = rise;
    D.text(ctx, "BIG DATA BOWL 2027", 70, y + 40, { size: 40, weight: 800, color: D.COLORS.offense });
    D.text(ctx, "Workshop", 70, y + 150, { size: 120, weight: 900 });
    D.text(ctx, "RenderATL × Cognition", 70, y + 220, { size: 40, weight: 700, color: D.COLORS.muted });
    ["Map the data", "Measure one drill", "Report n and uncertainty"].forEach((item, row) => {
      const itemAlpha = D.progress(t, 14.2 + row * 0.25, 14.6 + row * 0.25);
      D.dot(ctx, 92, y + 323 + row * 82, { radius: 12, color: [D.COLORS.offense, D.COLORS.defense, D.COLORS.hero][row], alpha: itemAlpha });
      D.text(ctx, item, 126, y + 338 + row * 82, { size: 46, weight: 800, alpha: itemAlpha });
    });
    const button = D.progress(t, 15.1, 15.6);
    const pulse = 1 + 0.025 * Math.sin((t - 15.6) * 6) * D.clamp(t - 15.6);
    ctx.save();
    ctx.globalAlpha = rise * button;
    ctx.translate(70, y + 640);
    ctx.scale(pulse, pulse);
    D.roundedRect(ctx, 0, 0, 860, 130, 65);
    ctx.fillStyle = D.COLORS.hero;
    ctx.fill();
    D.text(ctx, "REGISTER ON LUMA", 430, 84, { size: 54, weight: 900, color: "#06111d", align: "center" });
    ctx.restore();
    D.text(ctx, lumaLabel, 500, y + 830, { size: 36, weight: 700, color: D.COLORS.ink, align: "center", alpha: button });
    D.text(ctx, "All players and tracks shown are synthetic.", 500, y + 930, { size: 28, weight: 600, color: D.COLORS.muted, align: "center" });
    D.text(ctx, "Workshop results are exploratory.", 500, y + 972, { size: 28, weight: 600, color: D.COLORS.muted, align: "center" });
    ctx.restore();
  }

  function renderAt(ctx, seconds, options = {}) {
    const t = D.clamp(seconds, 0, DURATION);
    ctx.save();
    ctx.fillStyle = D.COLORS.night;
    ctx.fillRect(0, 0, D.WIDTH, D.HEIGHT);
    D.field(ctx, D.progress(t, 5.6, 7.0), D.progress(t, 6.0, 7.6));
    global.Chart.chart(ctx, t, DATA.cohort);
    global.Chart.metricCards(ctx, t, global.Chart.chartPoint(DATA.cohort.players[HERO_INDEX]));
    global.Chart.cohortDots(ctx, t, DATA.cohort, morphTarget);
    players(ctx, t);
    ball(ctx, t);
    heroReadout(ctx, t);
    header(ctx, t);
    sampleLabel(ctx, t);
    callToAction(ctx, t, options.lumaLabel || "Link in post");
    captions(ctx, t);
    ctx.restore();
  }

  global.Scene = { DURATION, CAPTIONS, renderAt };
})(window);
