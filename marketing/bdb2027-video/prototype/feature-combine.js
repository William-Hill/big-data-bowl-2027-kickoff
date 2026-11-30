// Combine beats of the feature cut: the A-vs-B 40 race and the real 2025 class strip chart.
(function (global) {
  "use strict";

  const D = global.Draw;
  const K = global.ClassData;
  const LANES = { left: 110, right: 930, A: 760, B: 940 };
  const CHART = { left: 150, right: 930, top: 640, row: 50, min: 4.2, max: 5.5 };
  const runSeconds = (t) => D.clamp((t - 0.15) * 1.75, 0, 6);
  // Smooth acceleration that covers 40 yards in the listed time.
  const yardsAt = (s, forty) => {
    const tau = 0.7, top = 40 / (forty - tau * (1 - Math.exp(-forty / tau)));
    return Math.min(40, top * (s - tau * (1 - Math.exp(-s / tau))));
  };
  const chartX = (forty) => D.mix(CHART.left, CHART.right, (forty - CHART.min) / (CHART.max - CHART.min));
  const rowY = (index) => CHART.top + 40 + index * CHART.row;
  const EDGE_ROW = K.rows.findIndex(([position]) => position === "EDGE");

  const DOTS = [];
  K.rows.forEach(([position, times], row) => {
    const seen = {};
    times.forEach((forty) => {
      const bucket = Math.round(forty * 40);
      const k = (seen[bucket] = (seen[bucket] || 0) + 1) - 1;
      DOTS.push({ position, row, forty, x: chartX(forty), y: rowY(row) + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 9 });
    });
  });
  const marker = (key) => ({ x: chartX(K.players[key].forty), y: rowY(EDGE_ROW) });

  function race(ctx, t) {
    const alpha = 1 - D.progress(t, 3.0, 3.4);
    if (alpha <= 0) return;
    const s = runSeconds(t);
    ctx.save();
    ctx.globalAlpha = alpha;
    D.text(ctx, `40-YARD DASH · ${K.season} NFL COMBINE`, LANES.left, 600, { size: 28, weight: 800, color: D.COLORS.muted });
    ["A", "B"].forEach((key) => {
      const p = K.players[key], y = LANES[key];
      const x = D.mix(LANES.left, LANES.right, yardsAt(s, p.forty) / 40);
      const color = key === "A" ? D.COLORS.hero : D.COLORS.offense;
      D.text(ctx, `${p.label} · ${p.position}`, LANES.left, y - 70, { size: 30, weight: 900, color });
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
    const gap = D.progress(t, 2.75, 3.0);
    D.pill(ctx, `SAME POSITION · ROOKIE CLASS · ${(K.players.B.forty - K.players.A.forty).toFixed(1)} s APART`, LANES.left, 1080, { size: 30, color: D.COLORS.hero });
    D.text(ctx, "Real players, names withheld · 40s rounded", LANES.left, 1160, { size: 26, weight: 600, color: D.COLORS.muted, alpha: 0.4 + 0.6 * gap });
    ctx.restore();
  }

  function chart(ctx, t) {
    const alpha = D.progress(t, 3.1, 3.6) * (1 - D.progress(t, 9.2, 9.6));
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    D.text(ctx, `EVERY ${K.season} COMBINE 40 · n = ${K.count} players`, 70, 610, { size: 30, weight: 800, color: D.COLORS.offense });
    const highlight = D.progress(t, 5.6, 6.2);
    K.rows.forEach(([position], row) => {
      const edge = row === EDGE_ROW;
      if (edge && highlight > 0) {
        ctx.fillStyle = `rgba(255, 209, 102, ${0.12 * highlight})`;
        ctx.fillRect(60, rowY(row) - 24, 900, 48);
      }
      D.text(ctx, position, 70, rowY(row) + 9, { size: 24, weight: 800, color: edge && highlight > 0.5 ? D.COLORS.hero : D.COLORS.muted, font: D.MONO });
    });
    for (let s = 4.4; s <= 5.41; s += 0.2) {
      const x = chartX(s);
      ctx.fillStyle = "rgba(226, 236, 231, 0.12)";
      ctx.fillRect(x - 1, CHART.top + 10, 2, K.rows.length * CHART.row + 10);
      D.text(ctx, s.toFixed(1), x, CHART.top + K.rows.length * CHART.row + 56, { size: 22, weight: 700, color: D.COLORS.muted, align: "center", font: D.MONO });
    }
    D.text(ctx, "40-yard time (s) →", CHART.right, CHART.top + K.rows.length * CHART.row + 92, { size: 22, weight: 700, color: D.COLORS.muted, align: "right" });
    DOTS.forEach((d, index) => {
      const appear = D.progress(t, 3.3 + d.row * 0.12 + (index % 7) * 0.02, 3.7 + d.row * 0.12);
      const dim = d.row === EDGE_ROW ? 1 : 1 - 0.6 * highlight;
      D.dot(ctx, d.x, d.y, { radius: 7, color: d.row === EDGE_ROW && highlight > 0 ? "#cfd8d3" : D.COLORS.offense, alpha: appear * dim });
    });
    D.text(ctx, K.attribution, 70, 1330, { size: 22, weight: 600, color: D.COLORS.muted });
    ctx.restore();
  }

  global.FeatureCombine = { race, chart, marker, DOTS, EDGE_ROW };
})(window);
