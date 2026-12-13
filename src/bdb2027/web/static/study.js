let lastStudy = null;
const get = id => document.getElementById(id);
const number = value => Number.isFinite(value) ? value.toFixed(3) : "Not estimable";
const interval = values => values ? `95% interval ${number(values[0])} to ${number(values[1])}` : "95% interval unavailable";

async function request(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    let detail = `The experiment failed (HTTP ${response.status}).`;
    try {
      const body = await response.json();
      if (typeof body.detail === "string" && body.detail) detail = body.detail;
    } catch {
      // A proxy can return an HTML or plain-text error.
    }
    throw new Error(detail);
  }
  return response.json();
}

async function loadPlan() {
  try {
    const plan = await request("/api/study/plan");
    get("question").textContent = plan.question;
    for (const [label, value] of [
      ["Drill", plan.drill], ["Population", `${plan.position}; at least ${plan.minimum_plays} eligible plays`],
      ["Feature", "Speed at the detected turn"], ["Outcome", "Mean separation at pass forward"],
      ["Baseline", "Forty-yard time"], ["Validation", "Leave one player out"],
    ]) {
      const term = document.createElement("dt");
      const description = document.createElement("dd");
      term.textContent = label;
      description.textContent = value;
      get("plan").append(term, description);
    }
    get("study-run").disabled = false;
  } catch (error) {
    showError(error);
  }
}

function showError(error) {
  get("study-error").textContent = error.message;
  get("study-error").hidden = false;
}

function renderPhase(diagnostics) {
  const svg = get("study-phase");
  svg.replaceChildren();
  const frames = diagnostics.first_valid_frames || [];
  const attempt = diagnostics.first_valid_attempt;
  if (!frames.length || !attempt) return;
  const maximumTime = Math.max(...frames.map(frame => frame.time), 1);
  const maximumSpeed = Math.max(...frames.map(frame => frame.speed), 1);
  const x = time => 35 + time / maximumTime * 730;
  const y = speed => 140 - speed / maximumSpeed * 115;
  const add = (name, attributes) => {
    const element = document.createElementNS("http://www.w3.org/2000/svg", name);
    for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
    svg.append(element);
    return element;
  };
  add("path", {
    d: frames.map((frame, index) => `${index ? "L" : "M"}${x(frame.time)},${y(frame.speed)}`).join(" "),
    fill: "none", stroke: "#0d6b4f", "stroke-width": 3,
  });
  add("line", { x1: x(attempt.turn_time), x2: x(attempt.turn_time), y1: 15, y2: 145, stroke: "#8d2c24", "stroke-dasharray": "5 4" });
  add("text", { x: 35, y: 165, "font-size": 13 }).textContent = `Time: 0 to ${maximumTime.toFixed(1)} seconds`;
  add("text", { x: 35, y: 14, "font-size": 13 }).textContent = `Speed: 0 to ${maximumSpeed.toFixed(1)} yd/s`;
  get("study-phase-label").textContent = `First valid attempt by sorted key. Red line: detected turn at ${attempt.turn_time.toFixed(2)} seconds.`;
}

function renderStudy(report) {
  const primary = report.primary;
  const validation = primary.validation;
  get("study-empty").hidden = true;
  get("study-report").hidden = false;
  get("study-n").textContent = primary.n;
  get("study-cohort").textContent = `${primary.input_players} receivers with the drill; both models use the same ${primary.n}.`;
  get("study-r").textContent = number(primary.partial_correlation.r);
  get("study-ci").textContent = `${interval(primary.partial_correlation.interval_95)}; n=${primary.n}`;
  get("study-mae").textContent = validation.available ? `${number(validation.mae_improvement_yards)} yd` : "Unavailable";
  get("study-decision").textContent = primary.decision === "exploratory_support" ? "The statistical criteria are met." : "The evidence does not meet the planned criteria.";
  get("study-interpretation").textContent = primary.decision_note;
  get("study-models").replaceChildren();
  if (validation.available) {
    for (const [label, value] of [["Forty only", validation.baseline_mae_yards], ["Forty + turn speed", validation.extended_mae_yards]]) {
      const row = document.createElement("tr");
      for (const text of [label, `${number(value)} yards`, primary.n]) {
        const cell = document.createElement("td");
        cell.textContent = text;
        row.append(cell);
      }
      get("study-models").append(row);
    }
  }
  get("study-checks").textContent = `${report.diagnostics.eligible_plays} eligible plays; unique player-play and tracking-frame keys. ${report.diagnostics.valid_attempts} of ${report.diagnostics.attempts} attempts have a detected turn.`;
  get("study-exclusions").textContent = `Player exclusions, applied in order: ${JSON.stringify(primary.excluded)}.`;
  get("study-sensitivity").textContent = `At least ${report.sensitivity.minimum_plays} plays: adjusted r=${number(report.sensitivity.partial_correlation.r)}; ${interval(report.sensitivity.partial_correlation.interval_95)}; n=${report.sensitivity.n}.`;
  get("study-run-id").textContent = `Run ${report.run_id}. Input, source, and plan SHA-256 fingerprints are in the downloaded evidence.`;
  get("study-command").textContent = report.command;
  get("study-limits").replaceChildren();
  for (const limitation of report.plan.limitations) {
    const item = document.createElement("li");
    item.textContent = limitation;
    get("study-limits").append(item);
  }
  renderPhase(report.diagnostics);
}

get("study-run").addEventListener("click", async () => {
  get("study-run").disabled = true;
  get("study-download").disabled = true;
  get("study-report").hidden = true;
  get("study-error").hidden = true;
  get("study-status").textContent = "Check input fingerprints, build the cohort, and evaluate both models.";
  try {
    lastStudy = await request("/api/study/run", { method: "POST" });
    renderStudy(lastStudy);
    get("study-status").textContent = lastStudy.cache_hit ? "Reused a run with matching input, plan, and source fingerprints." : "Saved a new exploratory run.";
    get("study-download").disabled = false;
  } catch (error) {
    lastStudy = null;
    get("study-status").textContent = "The run failed. Inspect the contract error.";
    showError(error);
  } finally {
    get("study-run").disabled = false;
  }
});

get("study-download").addEventListener("click", () => {
  if (!lastStudy) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(lastStudy, null, 2)], { type: "application/json" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `bdb-exploratory-${lastStudy.run_id}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

loadPlan();
