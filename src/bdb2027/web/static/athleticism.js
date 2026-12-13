const byId = id => document.getElementById(id);
const numeric = value => Number.isFinite(value) ? value.toFixed(3) : "Unavailable";
let plan, prepared, report, highest = 0, busy = false;

function definitionList(id, entries) {
  const list = byId(id); list.replaceChildren();
  for (const [label, value] of entries) {
    const term = document.createElement("dt"), description = document.createElement("dd");
    term.textContent = label; description.textContent = value; list.append(term, description);
  }
}
function list(id, entries) {
  const target = byId(id); target.replaceChildren();
  for (const text of entries) { const item = document.createElement("li"); item.textContent = text; target.append(item); }
}
function checks(id, entries) {
  const target = byId(id); target.replaceChildren();
  for (const [passed, text] of entries) {
    const item = document.createElement("li"), state = document.createElement("b"), label = document.createElement("span");
    state.textContent = passed ? "Passed" : "Not met"; label.textContent = text; item.append(state, label); target.append(item);
  }
}
function navigation() {
  document.querySelectorAll("[data-step]").forEach(button => { button.disabled = busy || Number(button.dataset.step) > highest; });
  document.querySelectorAll(".lab-primary").forEach(button => { button.disabled = busy || !plan; });
}
function showStage(index) {
  highest = Math.max(highest, index);
  document.querySelectorAll("[data-panel]").forEach(panel => { panel.hidden = Number(panel.dataset.panel) !== index; });
  document.querySelectorAll("[data-step]").forEach(button => {
    if (Number(button.dataset.step) === index) button.setAttribute("aria-current", "step");
    else button.removeAttribute("aria-current");
  });
  navigation();
  if (index > 0) window.scrollTo({ top: window.innerWidth > 850 ? 0 : document.querySelector(".lab-workspace").offsetTop, behavior: "instant" });
}
async function request(path, method = "GET") {
  const response = await fetch(`/api/athleticism/${path}`, { method });
  const body = await response.json();
  if (!response.ok) throw new Error(body.detail || "The request failed.");
  return body;
}
async function action(message, work) {
  busy = true; navigation(); byId("lab-error").hidden = true;
  byId("lab-status").textContent = message;
  document.querySelector(".lab-workspace").setAttribute("aria-busy", "true");
  try { await work(); }
  catch (error) { byId("lab-error").textContent = error.message; byId("lab-error").hidden = false; byId("lab-status").textContent = "The stage stopped. Inspect the error before retry."; }
  finally { busy = false; navigation(); document.querySelector(".lab-workspace").setAttribute("aria-busy", "false"); }
}
function renderModels() {
  const result = report.primary;
  byId("model-values").hidden = !result.available;
  byId("model-summary").textContent = result.available
    ? `${result.n} receivers. The added feature ${result.relative_improvement >= 0 ? "reduces" : "increases"} error by ${Math.abs(result.relative_improvement * 100).toFixed(1)}%.`
    : `${result.n} receivers. ${result.reason}`;
  if (!result.available) return;
  const svg = byId("model-chart"); svg.replaceChildren();
  const maximum = Math.max(result.baseline_mae, result.extended_mae, .001) * 1.15;
  const node = (tag, attributes, text) => {
    const item = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, value] of Object.entries(attributes)) item.setAttribute(key, value);
    if (text !== undefined) item.textContent = text;
    svg.append(item);
  };
  [["Draft only", result.baseline_mae, "#69776f"], ["Draft + vertical", result.extended_mae, "#0d6b4f"]].forEach(([label, value, color], index) => {
    const y = 25 + index * 85;
    node("text", { x: 0, y: y + 25, fill: "#18211d", "font-size": 20 }, label);
    node("rect", { x: 195, y, width: 490 * value / maximum, height: 38, fill: color, rx: 3 });
    node("text", { x: 715, y: y + 28, fill: "#18211d", "font-size": 28 }, numeric(value));
  });
  byId("model-interval").textContent = `Error improvement: ${numeric(result.mae_improvement)} yards per route. Bootstrap 95% interval: ${result.improvement_interval_95.map(numeric).join(" to ")}.`;
  const body = byId("model-folds"); body.replaceChildren();
  for (const fold of result.folds) {
    const row = document.createElement("tr");
    for (const value of [fold.year, fold.n, numeric(fold.baseline_mae), numeric(fold.extended_mae)]) {
      const cell = document.createElement("td"); cell.textContent = value; row.append(cell);
    }
    body.append(row);
  }
  byId("model-association").textContent = `Adjusted r = ${numeric(result.partial_r)}; 95% interval ${result.partial_interval_95.map(numeric).join(" to ")}; n=${result.n}. Validation remains exploratory.`;
}
function renderReview() {
  const result = report.primary;
  byId("review-heading").textContent = result.decision === "exploratory_support" ? "The exploratory criteria are met." : "The evidence does not meet the criteria.";
  const labels = {
    sample_minimum: "The cohort and each fold meet the minimum sample sizes.",
    positive_adjusted_interval: "The adjusted correlation interval lies above zero.",
    error_reduction_at_least_five_percent: "The overall prediction error falls by at least 5%.",
    positive_error_improvement_interval: "The error improvement interval lies above zero.",
    lower_error_in_every_class: "The error falls in each excluded class.",
  };
  checks("review-criteria", result.available ? Object.entries(result.criteria).map(([key, value]) => [value, labels[key]]) : [[false, result.reason]]);
  const sensitivity = report.sensitivity;
  const errorChange = sensitivity.available
    ? ` Error ${sensitivity.relative_improvement >= 0 ? "falls" : "rises"} by ${Math.abs(100 * sensitivity.relative_improvement).toFixed(1)}% (${numeric(sensitivity.baseline_mae)} to ${numeric(sensitivity.extended_mae)} yards per route).`
    : ` ${sensitivity.reason}`;
  byId("review-sensitivity").textContent = `At least ${plan.sensitivity_minimum_routes} routes: n=${sensitivity.n}.${errorChange} ${sensitivity.decision === "exploratory_support" ? "The exploratory criteria are met." : "The criteria are not met."}`;
  list("review-limit-list", [...plan.limitations, ...report.method_notes]);
}
async function downloadEvidence() {
  const evidence = await request(`report/${report.run_id}`);
  if (evidence.run_id !== report.run_id) throw new Error("The downloaded run does not match the displayed result.");
  const url = URL.createObjectURL(new Blob([JSON.stringify(evidence, null, 2)], { type: "application/json" }));
  const anchor = document.createElement("a"); anchor.href = url; anchor.download = `athleticism-${report.run_id}.json`;
  document.body.append(anchor); anchor.click(); anchor.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
document.querySelectorAll("[data-step]").forEach(button => button.addEventListener("click", () => showStage(Number(button.dataset.step))));
byId("check-fixture").addEventListener("click", () => action("Run the loader and model on synthetic data.", async () => {
  const result = await request("fixture", "POST");
  checks("fixture-checks", [
    [result.known_signal_detected, `Recover the known added signal from ${result.players} fictional players.`],
    [result.duplicate_rejected, "Reject the deliberately duplicated player-play key."],
    [result.explicit_zeros_checked === 144, "Resolve 144 zero-yard rows from explicit football events."],
  ]);
  byId("lab-status").textContent = `Synthetic checks complete in ${result.duration_seconds.toFixed(2)} seconds.`;
  showStage(1);
}));
byId("build-cohort").addEventListener("click", () => action("Read source tables, verify keys, and build the rookie cohort.", async () => {
  highest = 1; prepared = null; report = null;
  prepared = await request("prepare", "POST");
  const data = prepared.diagnostics;
  byId("cohort-n").textContent = data.eligible_players;
  definitionList("cohort-exclusions", Object.entries(data.excluded_players).map(([key, value]) => [key.replaceAll("_", " "), value]));
  definitionList("cohort-classes", Object.entries(data.class_counts));
  byId("cohort-routes").textContent = `${data.modeled_routes.toLocaleString()} qualifying routes across ${data.eligible_players} receivers. ${data.candidate_receivers} receivers entered the eligibility checks.`;
  list("cohort-contract", [...plan.route_contract, ...data.checks]);
  byId("lab-status").textContent = `A new cohort was saved in ${prepared.prepare_seconds.toFixed(2)} seconds. No cached result was used.`;
  showStage(2);
}));
byId("run-models").addEventListener("click", () => action("Fit the models and predict each excluded draft class.", async () => {
  highest = 2; report = null;
  report = await request(`run/${prepared.run_id}`, "POST");
  renderModels(); renderReview();
  byId("lab-status").textContent = "The model comparison and planned sensitivity are saved.";
  showStage(3);
}));
byId("review-evidence").addEventListener("click", () => showStage(4));
byId("save-evidence").addEventListener("click", () => action("Verify and download the saved evidence.", async () => {
  await downloadEvidence();
  definitionList("record-fields", [
    ["Run", report.run_id], ["Source tables", Object.keys(report.manifest.input_sha256).length],
    ["Human review", "Pending"], ["Agent reliability", "Not evaluated"],
  ]);
  byId("lab-status").textContent = "The evidence download matches this run.";
  showStage(5);
}));
byId("download-again").addEventListener("click", () => action("Download the evidence again.", downloadEvidence));
action("Load the fixed analysis plan.", async () => {
  plan = await request("plan"); byId("lab-question").textContent = plan.question;
  byId("plan-prediction").textContent = plan.prediction;
  byId("plan-exposure").textContent = plan.prior_exposure;
  list("plan-support", plan.support);
  definitionList("lab-plan", [
    ["Measurement", "Vertical jump, in inches"], ["Outcome", "Rookie receiving yards per route"],
    ["Baseline", "Log overall draft pick"], ["Eligibility", `Drafted WRs; at least ${plan.minimum_routes} routes`],
    ["Validation", "Exclude one draft class at a time"],
  ]);
  byId("lab-status").textContent = "The plan is fixed. Read it before execution.";
  showStage(0);
});
