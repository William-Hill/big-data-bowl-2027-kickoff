const state = { options: null, lastResult: null, selectedPlayerId: null };

const elements = {
  form: document.querySelector("#experiment-form"),
  drill: document.querySelector("#drill"),
  feature: document.querySelector("#feature"),
  positionGroup: document.querySelector("#position-group"),
  outcome: document.querySelector("#outcome"),
  draftYear: document.querySelector("#draft-year"),
  season: document.querySelector("#season"),
  button: document.querySelector("#run-button"),
  status: document.querySelector("#data-status"),
  error: document.querySelector("#error-state"),
  loading: document.querySelector("#loading-state"),
  title: document.querySelector("#experiment-title"),
  headerCi: document.querySelector("#header-ci"),
  sample: document.querySelector("#sample-pill"),
  copyLink: document.querySelector("#copy-link"),
  footballCaveat: document.querySelector("#football-caveat"),
  dataCaveat: document.querySelector("#data-caveat"),
  featureR: document.querySelector("#feature-r"),
  featureN: document.querySelector("#feature-n"),
  featureCi: document.querySelector("#feature-ci"),
  fortyR: document.querySelector("#forty-r"),
  fortyCi: document.querySelector("#forty-ci"),
  partialR: document.querySelector("#partial-r"),
  partialCi: document.querySelector("#partial-ci"),
  players: document.querySelector("#player-count"),
  plot: document.querySelector("#scatter-plot"),
  rows: document.querySelector("#player-rows"),
  axisNote: document.querySelector("#axis-note"),
  tableNote: document.querySelector("#table-note"),
  exportCsv: document.querySelector("#export-csv"),
  recentRuns: document.querySelector("#recent-runs"),
};

function formatNumber(value, digits = 2) {
  return Number.isFinite(value) ? value.toFixed(digits) : "—";
}

function formatCorrelation(value) {
  return Number.isFinite(value) ? value.toFixed(3) : "—";
}

function formatInterval(interval) {
  if (!Array.isArray(interval) || interval.length !== 2) return "No interval";
  return `95% interval ${formatCorrelation(interval[0])} to ${formatCorrelation(interval[1])}`;
}

function showError(message) {
  elements.error.textContent = message;
  elements.error.hidden = false;
}

function clearError() {
  elements.error.hidden = true;
  elements.error.textContent = "";
}

function setLoading(isLoading) {
  elements.loading.hidden = !isLoading;
  elements.button.disabled = isLoading || !state.options;
  elements.button.textContent = isLoading ? "Running" : "Run experiment";
}

function addOptions(select, values, labeler) {
  for (const value of values) {
    const option = document.createElement("option");
    option.value = typeof value === "object" ? value.id : value;
    option.textContent = labeler(value);
    select.append(option);
  }
}

async function fetchJson(url) {
  const response = await fetch(url);
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || `Request failed with status ${response.status}`);
  return body;
}

async function initialize() {
  try {
    const status = await fetchJson("/api/status");
    renderStatus(status);
    if (!status.ready) {
      showError("The data root is incomplete. Use the synthetic fixture or attach competition data.");
      return;
    }
    const options = await fetchJson("/api/options");
    state.options = options;
    renderOptions(options);
    setControlsEnabled(true);
    await runExperiment();
  } catch (error) {
    renderStatus({ mode: "missing", ready: false, data_root: "Unavailable" });
    showError(error.message);
  }
}

function renderStatus(status) {
  const strong = elements.status.querySelector("strong");
  const mode = status.mode === "fixture" ? "Synthetic fixture" : status.mode === "data" ? "Competition data" : "Data missing";
  strong.textContent = `${mode} · ${status.data_root}`;
  elements.status.classList.toggle("ready", Boolean(status.ready));
  elements.status.classList.toggle("warning", !status.ready);
}

function renderOutcomeOptions(outcomes, positionGroup) {
  const compatible = positionGroup
    ? outcomes.filter(outcome => outcome.position_groups.includes(positionGroup))
    : outcomes;
  const previous = elements.outcome.value;
  elements.outcome.innerHTML = "";
  addOptions(elements.outcome, compatible, outcome => outcome.label);
  if (compatible.some(outcome => outcome.id === previous)) {
    elements.outcome.value = previous;
  } else if (compatible.length) {
    elements.outcome.value = compatible[0].id;
  }
}

function applyQueryParams(options) {
  const params = new URLSearchParams(window.location.search);
  const featureIds = options.features.map(item => item.id);
  const positionGroups = options.position_groups || [];
  const drill = params.get("drill");
  const feature = params.get("feature");
  const positionGroup = params.get("position_group");
  const outcome = params.get("outcome");
  const draftYear = params.get("draft_year");
  const season = params.get("season");
  if (drill && options.drills.includes(drill)) elements.drill.value = drill;
  if (feature && featureIds.includes(feature)) elements.feature.value = feature;
  if (positionGroup && positionGroups.includes(positionGroup)) {
    elements.positionGroup.value = positionGroup;
    renderOutcomeOptions(options.outcomes, positionGroup);
  }
  const availableOutcomes = Array.from(elements.outcome.options).map(opt => opt.value);
  if (outcome && availableOutcomes.includes(outcome)) elements.outcome.value = outcome;
  if (draftYear && options.draft_years.map(String).includes(draftYear)) elements.draftYear.value = draftYear;
  if (season && options.seasons.map(String).includes(season)) elements.season.value = season;
}
function renderOptions(options) {
  addOptions(elements.drill, options.drills, drill => drill);
  addOptions(elements.feature, options.features, feature => feature.label);
  addOptions(elements.positionGroup, options.position_groups || [], group => group);
  renderOutcomeOptions(options.outcomes, "");
  addOptions(elements.draftYear, options.draft_years, year => year);
  addOptions(elements.season, options.seasons, season => season);
  elements.drill.value = options.drills.includes(options.default_drill) ? options.default_drill : options.drills[0];
  elements.feature.value = "mean_speed_gain_after_turn";
  elements.outcome.value = "mean_player_get_off";
  applyQueryParams(options);
}

function setControlsEnabled(enabled) {
  for (const control of [elements.drill, elements.feature, elements.positionGroup, elements.outcome, elements.draftYear, elements.season]) {
    control.disabled = !enabled;
  }
  elements.button.disabled = !enabled;
}

async function runExperiment() {
  clearError();
  setLoading(true);
  const params = new URLSearchParams({
    drill: elements.drill.value,
    feature: elements.feature.value,
    outcome: elements.outcome.value,
  });
  if (elements.draftYear.value) params.set("draft_year", elements.draftYear.value);
  if (elements.season.value) params.set("season", elements.season.value);
  if (elements.positionGroup.value) params.set("position_group", elements.positionGroup.value);
  window.history.replaceState({}, "", `${window.location.pathname}?${params}`);
  try {
    const result = await fetchJson(`/api/experiment?${params}`);
    state.lastResult = result;
    if (elements.exportCsv) {
      elements.exportCsv.href = `/api/experiment.csv?${params}`;
      elements.exportCsv.hidden = false;
    }
    state.selectedPlayerId = null;
    renderExperiment(result);
    await refreshRecentRuns();
  } catch (error) {
    showError(error.message);
  } finally {
    setLoading(false);
  }
}

async function refreshRecentRuns() {
  if (!elements.recentRuns) return;
  try {
    const data = await fetchJson("/api/experiments?limit=10");
    renderRecentRuns(data.experiments || []);
  } catch {
    // Keep existing log display if unavailable.
  }
}

function renderRecentRuns(entries) {
  if (!entries.length) {
    elements.recentRuns.textContent = "No logged runs yet.";
    return;
  }
  elements.recentRuns.innerHTML = entries.map((entry, index) => {
    const p = entry.parameters || {};
    const label = `${p.drill} · ${p.feature} → ${p.outcome} (r=${formatCorrelation(entry.r)}, n=${entry.n})`;
    return `<button type="button" class="recent-run-btn" data-run-index="${index}">${escapeHtml(label)}</button>`;
  }).join("");
  elements.recentRuns.querySelectorAll(".recent-run-btn").forEach((btn, index) => {
    btn.addEventListener("click", () => {
      const p = entries[index].parameters || {};
      if (p.drill) elements.drill.value = p.drill;
      if (p.feature) elements.feature.value = p.feature;
      if (state.options) {
        elements.positionGroup.value = p.position_group ?? "";
        renderOutcomeOptions(state.options.outcomes, elements.positionGroup.value);
      }
      if (p.outcome) elements.outcome.value = p.outcome;
      elements.draftYear.value = p.draft_year ?? "";
      elements.season.value = p.season ?? "";
      runExperiment();
    });
  });
}

function renderExperiment(result) {
  const report = result.report;
  elements.title.textContent = `${result.feature.label} → ${result.outcome.label}`;
  elements.sample.textContent = `n=${report.feature.rows} · ${report.players} players`;
  elements.headerCi.textContent = `Exploratory · n=${report.feature.rows} · ${formatInterval(report.feature.interval_95)}`;
  elements.footballCaveat.textContent = result.outcome.football_caveat || `${result.drill} movement does not isolate scheme, alignment, role, or coaching.`;
  elements.dataCaveat.textContent = `${result.outcome.data_caveat || report.warning} Current sample n=${report.feature.rows}.`;
  elements.featureR.textContent = formatCorrelation(report.feature.correlation);
  elements.featureN.textContent = report.feature.rows;
  elements.featureCi.textContent = `${formatInterval(report.feature.interval_95)} · n=${report.feature.rows}`;
  elements.fortyR.textContent = formatCorrelation(report.forty_baseline.correlation);
  elements.fortyCi.textContent = `${formatInterval(report.forty_baseline.interval_95)} · n=${report.forty_baseline.rows}`;
  const partial = report.feature_given_forty || {};
  elements.partialR.textContent = formatCorrelation(partial.correlation);
  elements.partialCi.textContent = `${formatInterval(partial.interval_95)} · n=${partial.rows ?? 0}`;
  elements.players.textContent = `${report.players} joined players · exploratory`;
  elements.axisNote.textContent = `x: ${result.feature.label}; y: ${result.outcome.label}`;
  elements.tableNote.textContent = result.table_truncated ? `First ${result.rows.length} of ${result.row_count} rows.` : `${result.row_count} rows.`;
  renderPlot(result);
  renderRows(result);
}

function numericRows(result) {
  const feature = result.feature.id;
  const outcome = result.outcome.id;
  return result.rows.filter(row => Number.isFinite(row[feature]) && Number.isFinite(row[outcome]));
}

function scale(value, min, max, start, end) {
  if (max === min) return (start + end) / 2;
  return start + ((value - min) / (max - min)) * (end - start);
}

function renderPlot(result) {
  const rows = numericRows(result);
  if (rows.length < 2) {
    elements.plot.innerHTML = `<div class="chart-empty">Not enough numeric rows for a plot.</div>`;
    return;
  }
  const feature = result.feature.id;
  const outcome = result.outcome.id;
  const width = 860;
  const height = 360;
  const left = 58;
  const right = 24;
  const top = 22;
  const bottom = 48;
  const xs = rows.map(row => row[feature]);
  const ys = rows.map(row => row[outcome]);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const x = value => scale(value, minX, maxX, left, width - right);
  const y = value => scale(value, minY, maxY, height - bottom, top);
  const gridYs = [0, 0.25, 0.5, 0.75, 1].map(part => top + part * (height - top - bottom));
  const points = rows.map(row => {
    const cx = x(row[feature]);
    const cy = y(row[outcome]);
    const label = `${row.display_name}: feature ${formatNumber(row[feature])}, outcome ${formatNumber(row[outcome])}`;
    return `<circle class="point" data-player-id="${escapeHtml(row.nfl_id)}" tabindex="0" role="button" aria-label="${escapeHtml(label)}" cx="${cx.toFixed(2)}" cy="${cy.toFixed(2)}" r="6"><title>${escapeHtml(label)}</title></circle>`;
  }).join("");
  elements.plot.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" role="group" aria-label="Player scatter points">
      ${gridYs.map(gy => `<line class="grid-line" x1="${left}" y1="${gy}" x2="${width - right}" y2="${gy}"></line>`).join("")}
      <line class="axis-line" x1="${left}" y1="${height - bottom}" x2="${width - right}" y2="${height - bottom}"></line>
      <line class="axis-line" x1="${left}" y1="${top}" x2="${left}" y2="${height - bottom}"></line>
      <text class="axis" x="${left}" y="${height - 15}">${formatNumber(minX)}</text>
      <text class="axis" x="${width - right}" y="${height - 15}" text-anchor="end">${formatNumber(maxX)}</text>
      <text class="axis" x="8" y="${y(maxY).toFixed(2)}">${formatNumber(maxY)}</text>
      <text class="axis" x="8" y="${y(minY).toFixed(2)}">${formatNumber(minY)}</text>
      ${points}
    </svg>`;
  bindSelectionHandlers(elements.plot.querySelectorAll(".point"));
}

function renderRows(result) {
  const feature = result.feature.id;
  const outcome = result.outcome.id;
  if (!result.rows.length) {
    elements.rows.innerHTML = `<tr><td colspan="7" class="empty-cell">The join returned no rows.</td></tr>`;
    return;
  }
  elements.rows.innerHTML = result.rows.slice(0, 20).map(row => `
    <tr class="player-row" data-player-id="${escapeHtml(row.nfl_id)}" tabindex="0" aria-label="${escapeHtml(row.display_name)} (${escapeHtml(row.position || "unknown")})">
      <td><strong>${escapeHtml(row.display_name)}</strong><br><small>${escapeHtml(row.college || "")}</small></td>
      <td>${escapeHtml(row.position || "—")}</td>
      <td class="numeric">${formatNumber(row[feature])}</td>
      <td class="numeric">${formatNumber(row[outcome])} <small>(${row.opportunity_count ?? 0})</small></td>
      <td class="numeric">${formatNumber(row.forty)}</td>
      <td class="numeric">${row.valid_attempts}</td>
      <td class="numeric">${row.player_play_rows}</td>
    </tr>`).join("");
  bindSelectionHandlers(elements.rows.querySelectorAll(".player-row"));
}

function selectPlayer(playerId) {
  state.selectedPlayerId = playerId;
  for (const el of document.querySelectorAll("[data-player-id]")) {
    const matched = el.dataset.playerId === playerId;
    el.classList.toggle("is-selected", matched);
    el.setAttribute("aria-pressed", String(matched));
  }
}

function bindSelectionHandlers(nodeList) {
  for (const el of nodeList) {
    const activate = () => selectPlayer(el.dataset.playerId);
    el.addEventListener("click", activate);
    el.addEventListener("focus", activate);
    el.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        activate();
      }
    });
  }
}

if (elements.copyLink) {
  elements.copyLink.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      elements.copyLink.textContent = "Copied";
      setTimeout(() => { elements.copyLink.textContent = "Copy link"; }, 1500);
    } catch {
      elements.copyLink.textContent = "URL ready";
    }
  });
}

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;",
  })[character]);
}

elements.positionGroup.addEventListener("change", () => {
  if (state.options) renderOutcomeOptions(state.options.outcomes, elements.positionGroup.value);
});

elements.form.addEventListener("submit", event => {
  event.preventDefault();
  runExperiment();
});

initialize();
