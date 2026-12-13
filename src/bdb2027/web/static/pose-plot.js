// Draw the saved synthetic observations without connecting across missing frames.
export function renderPoseExample(example) {
  const panel = document.getElementById("pose-example");
  panel.hidden = !example;
  if (!example) return;
  const svg = document.getElementById("pose-chart");
  svg.replaceChildren();
  const make = (tag, attributes, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, String(value));
    if (text) node.textContent = text;
    svg.append(node);
    return node;
  };
  const x = time => 60 + time * 630;
  const y = value => 230 - value / example.known_peak * 180;
  make("line", {x1:60, x2:690, y1:230, y2:230, stroke:"#536658"});
  make("line", {x1:60, x2:60, y1:35, y2:230, stroke:"#536658"});
  for (const time of [0, 0.25, 0.5, 0.75, 1]) {
    make("text", {x:x(time), y:255, "text-anchor":"middle", fill:"#26382e", "font-size":16}, `${time}s`);
  }
  make("text", {x:60, y:22, fill:"#26382e", "font-size":16}, "Normalized lateral pelvis displacement");
  const path = (series, color, width) => {
    let previous = null, commands = [];
    for (const [time, value] of series) {
      if (value === null) { previous = null; continue; }
      const connected = previous !== null && time - previous <= 1.5 / 60 + 1e-9;
      commands.push(`${connected ? "L" : "M"} ${x(time)} ${y(value)}`);
      previous = time;
    }
    make("path", {d:commands.join(" "), fill:"none", stroke:color, "stroke-width":width});
  };
  path(example.complete, "#1672a3", 5);
  path(example.observed, "#a74416", 3);
  const naive = Math.max(...example.observed.filter(([, value]) => value !== null).map(([, value]) => value));
  make("line", {x1:60, x2:690, y1:y(naive), y2:y(naive), stroke:"#a74416", "stroke-dasharray":"5 5"});
  document.getElementById("pose-example-values").textContent =
    `Known peak: ${example.known_peak.toFixed(3)}. Naive peak: ${naive.toFixed(3)}. Guarded peak: unavailable.`;
}
