// Combine metric cards and the exploratory scatter chart. Both draw synthetic values only.
(function (global) {
  "use strict";

  const D = global.Draw;
  const AREA = { left: 170, right: 930, top: 680, bottom: 1290 };
  const X_RANGE = [0.4, 2.9];
  const Y_RANGE = [0.96, 0.66];

  const chartX = (value) => D.mix(AREA.left, AREA.right, (value - X_RANGE[0]) / (X_RANGE[1] - X_RANGE[0]));
  const chartY = (value) => D.mix(AREA.bottom, AREA.top, (value - Y_RANGE[0]) / (Y_RANGE[1] - Y_RANGE[0]));
  const chartPoint = (player) => ({ x: chartX(player.gain), y: chartY(player.outcome) });

  const METRICS = [
    { label: "40-YARD DASH", value: "4.52", unit: "s" },
    { label: "10-YARD SPLIT", value: "1.58", unit: "s" },
    { label: "VERTICAL JUMP", value: "36.5", unit: "in" },
  ];

  function metricCards(ctx, t, target) {
    const collapse = D.progress(t, 2.85, 3.55);
    if (collapse >= 1) return;
    METRICS.forEach((metric, index) => {
      const arrive = index === 0 ? 1 : D.progress(t, 0.15 * index - 0.45, 0.15 * index - 0.05);
      const baseX = 120;
      const baseY = 640 + index * 230;
      const x = D.mix(baseX + (1 - arrive) * 220, target.x - 30, collapse);
      const y = D.mix(baseY, target.y - 30, collapse);
      const scale = D.mix(1, 0.07, collapse);
      ctx.save();
      ctx.globalAlpha = arrive * (1 - collapse * 0.6);
      ctx.translate(x, y);
      ctx.scale(scale, scale);
      D.roundedRect(ctx, 0, 0, 840, 196, 28);
      ctx.fillStyle = D.COLORS.panel;
      ctx.fill();
      ctx.strokeStyle = index === 0 ? D.COLORS.hero : D.COLORS.line;
      ctx.lineWidth = index === 0 ? 5 : 3;
      ctx.stroke();
      D.text(ctx, metric.label, 44, 66, { size: 34, weight: 800, color: D.COLORS.muted });
      D.text(ctx, metric.value, 44, 160, { size: 92, weight: 900, color: index === 0 ? D.COLORS.hero : D.COLORS.ink, font: D.MONO });
      D.text(ctx, metric.unit, 44 + metric.value.length * 57 + 16, 160, { size: 44, weight: 700, color: D.COLORS.muted });
      D.text(ctx, "SYNTHETIC #07 · EDGE", 800, 66, { size: 26, weight: 700, color: D.COLORS.offense, align: "right" });
      if (index === 0) sprint(ctx, t);
      ctx.restore();
    });
  }

  // A tiny 40-yard lane inside the first card: one dot runs it, so the opening moves but stays readable.
  function sprint(ctx, t) {
    const run = D.clamp((t - 0.3) / 2.2);
    const left = 420, right = 790, y = 140;
    ctx.strokeStyle = "rgba(226, 236, 231, 0.35)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(left, y);
    ctx.lineTo(right, y);
    ctx.stroke();
    for (let mark = 0; mark <= 4; mark += 1) ctx.fillRect(D.mix(left, right, mark / 4) - 1.5, y - 12, 3, 24);
    const x = D.mix(left, right, 1 - (1 - run) ** 1.6);
    ctx.fillStyle = D.COLORS.hero;
    ctx.fillRect(left, y - 3, x - left, 6);
    D.dot(ctx, x, y, { radius: 13, color: D.COLORS.hero });
    D.text(ctx, `${(run * 4.52).toFixed(2)} s`, right, y + 44, { size: 26, weight: 700, color: D.COLORS.muted, align: "right", font: D.MONO });
  }

  function regressionBand(cohort) {
    const { fit, players, n } = cohort;
    const slope = -fit.slope;
    const intercept = -fit.meanY - slope * fit.meanX;
    const residuals = players.map((p) => p.outcome - (intercept + slope * p.gain));
    const sigma = Math.sqrt(residuals.reduce((a, r) => a + r * r, 0) / (n - 2));
    const at = (x) => {
      const se = sigma * Math.sqrt(1 / n + (x - fit.meanX) ** 2 / fit.sxx);
      const y = intercept + slope * x;
      return { y, low: y - 1.96 * se, high: y + 1.96 * se };
    };
    return at;
  }

  function axes(ctx, reveal, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.strokeStyle = "rgba(226, 236, 231, 0.55)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(AREA.left, AREA.bottom - (AREA.bottom - AREA.top) * reveal);
    ctx.lineTo(AREA.left, AREA.bottom);
    ctx.lineTo(AREA.left + (AREA.right - AREA.left) * reveal, AREA.bottom);
    ctx.stroke();
    ctx.strokeStyle = "rgba(226, 236, 231, 0.12)";
    ctx.lineWidth = 2;
    for (let tick = 1; tick <= 4; tick += 1) {
      const y = D.mix(AREA.bottom, AREA.top, tick / 4);
      ctx.beginPath();
      ctx.moveTo(AREA.left, y);
      ctx.lineTo(AREA.left + (AREA.right - AREA.left) * reveal, y);
      ctx.stroke();
    }
    D.text(ctx, "Speed gain after the turn (yd/s) →", AREA.right, AREA.bottom + 58, { size: 30, weight: 700, color: D.COLORS.muted, align: "right", alpha: reveal });
    ctx.save();
    ctx.translate(AREA.left - 34, AREA.bottom);
    ctx.rotate(-Math.PI / 2);
    D.text(ctx, "Faster get-off →", 0, 0, { size: 30, weight: 700, color: D.COLORS.muted, alpha: reveal });
    ctx.restore();
    ctx.restore();
  }

  function chart(ctx, t, cohort) {
    const fade = 1 - D.progress(t, 6.0, 6.9);
    if (t < 2.9 || fade <= 0) return;
    const reveal = D.progress(t, 3.0, 3.6);
    axes(ctx, reveal, fade);
    const band = D.progress(t, 4.3, 5.0) * fade;
    if (band > 0) {
      const at = regressionBand(cohort);
      ctx.save();
      ctx.globalAlpha = band;
      ctx.beginPath();
      for (let x = X_RANGE[0]; x <= X_RANGE[1] + 1e-9; x += 0.05) ctx.lineTo(chartX(x), chartY(at(x).high));
      for (let x = X_RANGE[1]; x >= X_RANGE[0] - 1e-9; x -= 0.05) ctx.lineTo(chartX(x), chartY(at(x).low));
      ctx.closePath();
      ctx.fillStyle = "rgba(255, 216, 77, 0.16)";
      ctx.fill();
      ctx.strokeStyle = D.COLORS.hero;
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.moveTo(chartX(X_RANGE[0]), chartY(at(X_RANGE[0]).y));
      ctx.lineTo(chartX(X_RANGE[1]), chartY(at(X_RANGE[1]).y));
      ctx.stroke();
      ctx.restore();
    }
    const labels = D.progress(t, 4.5, 5.1) * fade;
    if (labels > 0) {
      const [low, high] = cohort.ci;
      D.pill(ctx, `n = ${cohort.n} synthetic players`, AREA.left + 24, AREA.top - 40, { color: D.COLORS.offense, size: 28 });
      D.text(ctx, `r = ${cohort.r.toFixed(2)}   95% CI [${low.toFixed(2)}, ${high.toFixed(2)}]`, AREA.left + 24, AREA.top + 30, {
        size: 30, weight: 700, color: D.COLORS.ink, font: D.MONO, alpha: labels,
      });
      ctx.save();
      ctx.globalAlpha = labels;
      D.pill(ctx, "EXPLORATORY", AREA.right, AREA.top - 40, { size: 28, align: "right" });
      ctx.restore();
    }
  }

  function cohortDots(ctx, t, cohort, morphTarget) {
    if (t < 3.2) return;
    cohort.players.forEach((player, index) => {
      const appear = D.progress(t, 3.25 + index * 0.025, 3.6 + index * 0.025);
      const from = chartPoint(player);
      const onField = index < 22;
      const morph = onField ? D.progress(t, 6.0 + index * 0.035, 7.4 + index * 0.035) : 0;
      if (onField && morph >= 1) return;
      const exit = onField ? 0 : D.progress(t, 5.9, 6.5);
      const to = onField ? morphTarget(index) : from;
      const color = onField ? to.color : "rgba(226, 236, 231, 0.75)";
      const base = index === 11 ? D.COLORS.hero : "rgba(226, 236, 231, 0.85)";
      D.dot(ctx, D.mix(from.x, to.x, morph), D.mix(from.y, to.y, morph), {
        radius: D.mix(index === 11 ? 13 : 9, to.radius || 9, morph) * (0.4 + 0.6 * appear),
        color: morph > 0.5 ? color : base,
        alpha: appear * (1 - exit),
      });
    });
  }

  global.Chart = { chartPoint, metricCards, chart, cohortDots };
})(window);
