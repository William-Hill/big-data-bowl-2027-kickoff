import { renderPoseExample } from "./pose-plot.js";

const get = id => document.getElementById(id);
let kind = new URLSearchParams(location.search).get("case") || "opportunity";
let token = null, report = null, reached = 0, current = 0;
function stage(index) {
  current = index;
  reached = Math.max(reached, index);
  document.querySelectorAll("[data-panel]").forEach(panel => { panel.hidden = Number(panel.dataset.panel) !== index; });
  document.querySelectorAll("[data-stage]").forEach(button => {
    button.disabled = Number(button.dataset.stage) > reached;
    if (Number(button.dataset.stage) === index) button.setAttribute("aria-current", "step");
    else button.removeAttribute("aria-current");
  });
  window.scrollTo({ top: 0, behavior: "instant" });
  const heading = document.querySelector(`[data-panel="${index}"] h2`);
  heading.tabIndex = -1;
  heading.focus({ preventScroll: true });
}
function list(id, values) {
  get(id).replaceChildren(...values.map(text => { const item = document.createElement("li"); item.textContent = text; return item; }));
}
async function request(path, method = "GET") {
  const response = await fetch(path, { method });
  if (!response.ok) {
    let detail;
    try { detail = (await response.json())?.detail; } catch { /* Keep the HTTP status for non-JSON errors. */ }
    throw new Error(typeof detail === "string" && detail ? detail : `Request failed (HTTP ${response.status}).`);
  }
  return response.json();
}
async function busy(button, work) {
  button.disabled = true;
  get("case-choice").disabled = true;
  document.querySelector(".lab-workspace").setAttribute("aria-busy", "true");
  document.querySelectorAll("[data-stage]").forEach(node => { node.disabled = true; });
  get("case-error").hidden = true;
  try { await work(); }
  catch (error) {
    get("case-error").textContent = error.message;
    get("case-error").hidden = false;
    get("case-status").textContent = "The action stopped. Correct the issue and run the checks again.";
    token = null; reached = 1; get("check").disabled = false; get("continue").hidden = true;
    get("fixture-result").hidden = true; stage(1);
  } finally {
    document.querySelector(".lab-workspace").setAttribute("aria-busy", "false");
    get("case-choice").disabled = false;
    button.disabled = false;
    stage(current);
  }
}
function render(value, description) {
  const result = value.summary;
  get("result-decision").textContent = `${result.decision} · ${description.kind}`;
  get("result-decision").dataset.status = result.decision === "Exploratory support" ? "support" : "review";
  get("result-headline").textContent = result.headline;
  get("interpretation").textContent = result.interpretation;
  get("metrics").replaceChildren(...result.metrics.map(([label, value]) => {
    const item = document.createElement("div"), term = document.createElement("dt"), amount = document.createElement("dd");
    term.textContent = label; amount.textContent = typeof value === "number" ? value.toLocaleString("en-US") : value;
    item.append(term, amount); return item;
  }));
  get("comparison-caption").textContent = kind === "pedigree" ? "Candidate identities require review. No performance model ran." : "Keep every planned comparison.";
  if (kind === "opportunity") {
    get("comparison-caption").textContent = "Draft pick adds to the position baseline. Forty time and college score add to draft pick and position.";
  }
  if (description.comparison_caption) get("comparison-caption").textContent = description.comparison_caption;
  get("comparison-metric").textContent = description.comparison_metric_label || "Lower error";
  renderPoseExample(result.example);
  get("comparisons").replaceChildren(...result.comparisons.map(row => {
    const line = document.createElement("tr");
    const metric = row.metric_text ?? (row.error_reduction_percent === null ? "Not calculated" : `${row.error_reduction_percent}%`);
    for (const text of [row.name, row.players, metric, row.decision]) {
      const cell = document.createElement("td"); cell.textContent = text; line.append(cell);
    }
    return line;
  }));
  get("diagnostics").textContent = JSON.stringify(result.diagnostics, null, 2);
  get("statistics").textContent = JSON.stringify(result.statistics, null, 2);
  list("limits", value.limits);
  get("run-id").textContent = `Execution ${value.execution_id} · Recalculated from the configured inputs.`;
  get("reproduce").textContent = value.reproduce;
  get("download").href = `/api/cases/evidence/${value.execution_id}`;
}
async function initialize() {
  try {
    const catalog = await request("/api/cases/catalog");
    if (!Object.hasOwn(catalog.cases, kind)) kind = "opportunity";
    const description = catalog.cases[kind];
    get("case-choice").value = kind;
    get("question").textContent = description.title;
    get("case-kind").textContent = description.kind;
    for (const [label, text] of [["Population", description.population], ["Outcome", description.outcome], ["Comparison", description.baseline]]) {
      const term = document.createElement("dt"), definition = document.createElement("dd");
      term.textContent = label; definition.textContent = text; get("definitions").append(term, definition);
    }
    get("contract").textContent = description.contract;
    get("analysis").textContent = description.analysis;
    get("decision-rule").textContent = description.decision;
    get("execute-description").textContent = description.analysis;
    if (kind === "pedigree") {
      get("execute-title").textContent = "Audit the source before a model.";
      get("execute").textContent = "Audit the local source files";
    }
    if (description.synthetic) {
      get("data-scope").textContent = "Synthetic geometry · No competition data";
      get("continue").textContent = "Continue to the synthetic experiment";
      get("execute-title").textContent = "Run the synthetic counterexample.";
      get("execute").textContent = "Generate and measure the fixed fixtures";
    }
    get("read-plan").disabled = false;
    get("read-plan").onclick = () => stage(1);
    get("check").onclick = () => busy(get("check"), async () => {
      reached = 1; report = null; token = null;
      get("execute").hidden = false; get("continue").hidden = true;
      get("fixture-result").hidden = true; get("download").removeAttribute("href");
      get("case-status").textContent = "Run the calculation on fictional data.";
      const fixture = await request(`/api/cases/${kind}/check`, "POST");
      token = fixture.execution_id;
      get("fixture-title").textContent = `Checks pass for ${fixture.players} fictional players.`;
      list("fixture-checks", fixture.checks);
      get("fixture-scope").textContent = fixture.scope;
      get("fixture-result").hidden = false; get("continue").hidden = false;
      get("case-status").textContent = description.synthetic
        ? "The checks pass. The next step also uses synthetic data."
        : "The synthetic checks pass. Real-data checks still apply.";
    });
    get("continue").onclick = () => stage(2);
    get("execute").onclick = () => busy(get("execute"), async () => {
      get("case-status").textContent = "Read the inputs and calculate the result.";
      report = await request(`/api/cases/${kind}/run/${token}`, "POST");
      render(report, description); stage(3);
      get("case-status").textContent = "The calculation completed. Review the result and its limits.";
      get("execute").hidden = true;
    });
    get("review").onclick = () => stage(4);
    get("case-choice").onchange = event => { location.href = `/case-lab.html?case=${encodeURIComponent(event.target.value)}`; };
    document.querySelectorAll("[data-stage]").forEach(button => { button.onclick = () => stage(Number(button.dataset.stage)); });
  } catch (error) {
    get("case-error").textContent = error.message; get("case-error").hidden = false;
  }
}
initialize();
