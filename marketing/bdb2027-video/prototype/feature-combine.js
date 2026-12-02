// Combine beats of the feature cut: a 40 race, then the matched measurables of Players A and B.
(function (global) {
  "use strict";

  const D = global.Draw;
  const K = global.ClassData;
  const LANES = { left: 110, right: 930, A: 760, B: 940 };
  const COLUMN = { A: 300, B: 780 };
  const runSeconds = (t) => D.clamp((t - 0.15) * 1.75, 0, 6);
  // Smooth acceleration that covers 40 yards in the listed time.
  const yardsAt = (s, forty) => {
    const tau = 0.7, top = 40 / (forty - tau * (1 - Math.exp(-forty / tau)));
    return Math.min(40, top * (s - tau * (1 - Math.exp(-s / tau))));
  };
  const badge = (key) => ({ x: COLUMN[key], y: 690 });

  function race(ctx, t) {
    const alpha = 1 - D.progress(t, 3.0, 3.4);
    if (alpha <= 0) return;
    const s = runSeconds(t);
    ctx.save();
    ctx.globalAlpha = alpha;
    D.text(ctx, "40-YARD DASH · NFL COMBINE", LANES.left, 600, { size: 28, weight: 800, color: D.COLORS.muted });
    ["A", "B"].forEach((key) => {
      const p = K.players[key], y = LANES[key], color = K.colors[key];
      const x = D.mix(LANES.left, LANES.right, yardsAt(s, p.forty) / 40);
      D.text(ctx, `${p.label} · WR`, LANES.left, y - 70, { size: 30, weight: 900, color });
      D.text(ctx, Math.min(s, p.forty).toFixed(1), LANES.right, y - 52, { size: 76, weight: 900, color, align: "right", font: D.MONO });
      ctx.strokeStyle = "rgba(226, 236, 231, 0.3)";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(LANES.left, y);
      ctx.lineTo(LANES.right, y);
      ctx.stroke();
      ctx.fillStyle = color;
      ctx.fillRect(LANES.left, y - 4, x - LANES.left, 8);
      D.dot(ctx, x, y, { radius: 18, color, label: key });
    });
    D.pill(ctx, "SAME 40 TO THE TENTH OF A SECOND", LANES.left, 1080, { size: 30, color: D.COLORS.hero });
    D.text(ctx, "Real players, names withheld · values rounded", LANES.left, 1160, { size: 26, weight: 600, color: D.COLORS.muted });
    ctx.restore();
  }

  function cards(ctx, t) {
    const alpha = D.progress(t, 3.1, 3.6) * (1 - D.progress(t, 9.0, 9.4));
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, 70, 620, 940, 640, 28);
    ctx.fillStyle = D.COLORS.panel;
    ctx.fill();
    ctx.strokeStyle = D.COLORS.line;
    ctx.lineWidth = 2;
    ctx.stroke();
    ["A", "B"].forEach((key) => {
      D.dot(ctx, COLUMN[key], 690, { radius: 22, color: K.colors[key], label: key, ring: 34 });
      D.text(ctx, K.players[key].label, COLUMN[key], 770, { size: 30, weight: 900, color: K.colors[key], align: "center" });
    });
    K.measurables.forEach(([label, a, b, symbol], row) => {
      const y = 870 + row * 84;
      const show = D.progress(t, 3.8 + row * 0.45, 4.2 + row * 0.45);
      D.text(ctx, label, 540, y - 34, { size: 20, weight: 800, color: D.COLORS.muted, align: "center", alpha: show });
      D.text(ctx, a, COLUMN.A, y + 10, { size: 46, weight: 900, align: "center", font: D.MONO, alpha: show });
      D.text(ctx, b, COLUMN.B, y + 10, { size: 46, weight: 900, align: "center", font: D.MONO, alpha: show });
      D.text(ctx, symbol, 540, y + 10, { size: 44, weight: 900, color: D.COLORS.hero, align: "center", alpha: show });
    });
    D.pill(ctx, `MATCHED FROM ${K.pool} WRs · 40+ DEEP TARGETS · ${K.span}`, 70, 1300, { size: 24, color: D.COLORS.offense });
    D.text(ctx, K.attribution, 70, 1370, { size: 22, weight: 600, color: D.COLORS.muted });
    ctx.restore();
  }

  global.FeatureCombine = { race, cards, badge };
})(window);
