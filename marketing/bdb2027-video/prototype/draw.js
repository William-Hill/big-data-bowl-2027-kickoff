// Drawing primitives for the 1080x1920 prototype: field, player dots, trails, chart, and cards.
(function (global) {
  "use strict";

  const WIDTH = 1080;
  const HEIGHT = 1920;
  const FONT = '"Inter", "Helvetica Neue", Arial, "DejaVu Sans", sans-serif';
  const MONO = '"JetBrains Mono", "SFMono-Regular", Menlo, "DejaVu Sans Mono", monospace';
  const COLORS = {
    night: "#06111d",
    turf: "#0d3a2a",
    turfAlt: "#0f4130",
    chalk: "rgba(236, 244, 238, 0.42)",
    offense: "#7fdcff",
    defense: "#ff9f5a",
    hero: "#ffd84d",
    ink: "#f4f7f5",
    muted: "rgba(226, 236, 231, 0.72)",
    panel: "rgba(8, 20, 33, 0.86)",
    line: "rgba(127, 220, 255, 0.35)",
    caution: "#ffd84d",
  };
  const YARD = WIDTH / 53.3;
  const SCRIMMAGE_Y = 1010;
  const SCRIMMAGE_YARD_LINE = 40;

  const clamp = (value, low = 0, high = 1) => Math.min(Math.max(value, low), high);
  const ease = (u) => (u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2);
  const progress = (t, start, end) => ease(clamp((t - start) / (end - start)));
  const mix = (a, b, u) => a + (b - a) * u;
  const toPixels = (point) => ({ x: point.x * YARD, y: SCRIMMAGE_Y - point.y * YARD });

  function text(ctx, value, x, y, { size = 32, weight = 700, color = COLORS.ink, align = "left", font = FONT, alpha = 1 } = {}) {
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.fillStyle = color;
    ctx.textAlign = align;
    ctx.textBaseline = "alphabetic";
    ctx.font = `${weight} ${size}px ${font}`;
    ctx.fillText(value, x, y);
    ctx.restore();
  }

  function roundedRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function pill(ctx, label, x, y, { color = COLORS.caution, size = 24, align = "left" } = {}) {
    ctx.save();
    ctx.font = `800 ${size}px ${FONT}`;
    const width = ctx.measureText(label).width + size * 1.1;
    const left = align === "right" ? x - width : x;
    roundedRect(ctx, left, y - size * 1.05, width, size * 1.55, size * 0.4);
    ctx.fillStyle = "rgba(6, 17, 29, 0.78)";
    ctx.fill();
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.fillStyle = color;
    ctx.textBaseline = "alphabetic";
    ctx.fillText(label, left + size * 0.55, y);
    ctx.restore();
  }

  // yardsToGoal: distance from the line of scrimmage to the goal the offense attacks (up the frame).
  function field(ctx, alpha, reveal, { yardsToGoal = 100 - SCRIMMAGE_YARD_LINE, firstDown = 10 } = {}) {
    if (alpha <= 0) return;
    const parity = (n) => ((n % 2) + 2) % 2;
    ctx.save();
    ctx.globalAlpha = alpha;
    const offset = ((yardsToGoal % 5) + 5) % 5;
    for (let yard = -65 + offset; yard < 65; yard += 5) {
      const top = SCRIMMAGE_Y - (yard + 5) * YARD;
      ctx.fillStyle = parity((yardsToGoal - yard) / 5) === 0 ? COLORS.turf : COLORS.turfAlt;
      ctx.fillRect(0, top, WIDTH, 5 * YARD + 1);
    }
    if (yardsToGoal < 60) {
      ctx.fillStyle = "rgba(255, 159, 90, 0.16)";
      ctx.fillRect(0, SCRIMMAGE_Y - (yardsToGoal + 10) * YARD, WIDTH, 10 * YARD);
    }
    const drawn = clamp(reveal);
    ctx.strokeStyle = COLORS.chalk;
    ctx.fillStyle = COLORS.chalk;
    for (let yard = -50; yard <= 50; yard += 1) {
      const y = SCRIMMAGE_Y - yard * YARD;
      const toGoal = yardsToGoal - yard;
      if (y < -20 || y > HEIGHT + 20 || toGoal < -10) continue;
      const lineFraction = clamp(drawn * 1.4 - Math.abs(yard) / 80);
      if (toGoal % 5 === 0) {
        ctx.lineWidth = toGoal === 0 ? 7 : 3;
        ctx.beginPath();
        ctx.moveTo(WIDTH / 2 - (WIDTH / 2) * lineFraction, y);
        ctx.lineTo(WIDTH / 2 + (WIDTH / 2) * lineFraction, y);
        ctx.stroke();
      } else if (lineFraction > 0 && toGoal > 0) {
        for (const hashYard of [0.6, 23.58, 29.72, 52.7]) ctx.fillRect(hashYard * YARD - 9, y - 1.5, 18, 3);
      }
      if (toGoal % 10 === 0 && toGoal > 0 && toGoal < 100 && lineFraction > 0.5) {
        const label = String(Math.min(toGoal, 100 - toGoal));
        for (const [x, angle] of [[12 * YARD, -Math.PI / 2], [41.3 * YARD, Math.PI / 2]]) {
          ctx.save();
          ctx.translate(x, y);
          ctx.rotate(angle);
          text(ctx, label, 0, 20, { size: 58, weight: 800, color: "rgba(236, 244, 238, 0.2)", align: "center" });
          ctx.restore();
        }
      }
    }
    const lineOfScrimmage = clamp(drawn * 2 - 1);
    ctx.lineWidth = 5;
    ctx.strokeStyle = `rgba(80, 160, 255, ${0.85 * lineOfScrimmage})`;
    ctx.beginPath();
    ctx.moveTo(0, SCRIMMAGE_Y);
    ctx.lineTo(WIDTH, SCRIMMAGE_Y);
    ctx.stroke();
    ctx.strokeStyle = `rgba(255, 216, 77, ${0.75 * lineOfScrimmage})`;
    ctx.beginPath();
    ctx.moveTo(0, SCRIMMAGE_Y - firstDown * YARD);
    ctx.lineTo(WIDTH, SCRIMMAGE_Y - firstDown * YARD);
    ctx.stroke();
    ctx.restore();
  }

  function dot(ctx, x, y, { radius = 16, color = COLORS.offense, label = "", alpha = 1, ring = 0 } = {}) {
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha *= alpha;
    if (ring > 0) {
      ctx.setLineDash([8, 8]);
      ctx.strokeStyle = color;
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(x, y, ring, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
    }
    ctx.shadowColor = color;
    ctx.shadowBlur = radius * 1.2;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.lineWidth = 3;
    ctx.strokeStyle = "rgba(6, 17, 29, 0.85)";
    ctx.stroke();
    if (label && radius >= 13) {
      if (label.length > 2) radius *= 0.8;
      text(ctx, label, x, y + radius * 0.36, { size: radius * 0.95, weight: 800, color: "#06111d", align: "center" });
    }
    ctx.restore();
  }

  function trail(ctx, player, playSeconds, color, emphasis) {
    const hz = global.SyntheticData.TRACKING_HZ;
    const lastFrame = Math.min(Math.floor(playSeconds * hz), player.frames.length - 1);
    if (lastFrame < 1) return;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.globalAlpha = emphasis ? 0.75 : 0.32;
    ctx.lineWidth = emphasis ? 5 : 3;
    ctx.beginPath();
    for (let k = 0; k <= lastFrame; k += 1) {
      const p = toPixels(player.frames[k]);
      if (k === 0) ctx.moveTo(p.x, p.y);
      else ctx.lineTo(p.x, p.y);
    }
    ctx.stroke();
    ctx.fillStyle = color;
    for (let k = 0; k <= lastFrame; k += 1) {
      const p = toPixels(player.frames[k]);
      ctx.globalAlpha = (emphasis ? 0.95 : 0.55) * (0.35 + 0.65 * (k / lastFrame));
      ctx.beginPath();
      ctx.arc(p.x, p.y, emphasis ? 5 : 3.5, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  global.Draw = { WIDTH, HEIGHT, FONT, MONO, COLORS, YARD, clamp, ease, progress, mix, toPixels, text, roundedRect, pill, field, dot, trail };
})(window);
