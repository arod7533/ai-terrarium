"use strict";
const $ = id => document.getElementById(id);
let token = sessionStorage.getItem("terrarium-control-token") || "";
let selected = null;
let inspectionVersion = "";
let currentRun = null;
let selectedDecision = null;
let runOffset = 0;
let eventPage = 0;
let refreshGeneration = 0;
let refreshPending = 0;
let inspectionGeneration = 0;
let searchTimer;

// Copy button helper for JSON pre elements
function addCopyButtons() {
  document.querySelectorAll("pre").forEach(pre => {
    if (pre.querySelector(".copy-btn")) return; // Already has button
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "copy-btn";
    btn.textContent = "Copy";
    btn.style.cssText = `
      position: absolute;
      top: 4px;
      right: 4px;
      padding: 4px 8px;
      font-size: 12px;
      cursor: pointer;
      background: #2a2a2a;
      color: #fff;
      border: 1px solid #555;
      border-radius: 3px;
      z-index: 10;
    `;
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      try {
        await navigator.clipboard.writeText(pre.textContent);
        btn.textContent = "Copied!";
        btn.style.background = "#4a4a4a";
        setTimeout(() => {
          btn.textContent = "Copy";
          btn.style.background = "#2a2a2a";
        }, 2000);
      } catch (err) {
        btn.textContent = "Failed";
        setTimeout(() => { btn.textContent = "Copy"; }, 2000);
      }
    });
    pre.style.position = "relative";
    pre.appendChild(btn);
  });
}

const RUN_PAGE_SIZE = 8;
const EVENT_PAGE_SIZE = 15;
const conditionName = value => ({baseline: "Original baseline", baseline_balanced: "Balanced baseline", exploration: "Exploration", private_continuity: "Exploration + private continuity", memory_diagnostic: "Memory diagnostic (assigned task)"}[value] || value);
const usd = micro => `$${((micro || 0) / 1e6).toFixed(6)}`;
function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}
async function api(path, body) {
  const response = await fetch(path, {method: body === undefined ? "GET" : "POST",
    headers: {"X-Control-Token": token, "Content-Type": "application/json"},
    body: body === undefined ? undefined : JSON.stringify(body)});
  const result = await response.json();
  if (!response.ok) throw new Error(typeof result.detail === "string" ? result.detail : JSON.stringify(result.detail));
  return result;
}
function message(text) { $("message").textContent = text; }
async function refresh() {
  refreshPending++;
  try { return await refreshState(); }
  finally { refreshPending--; }
}
async function refreshState() {
  const generation = ++refreshGeneration;
  const query = new URLSearchParams({limit: RUN_PAGE_SIZE, offset: runOffset, q: $("run-search").value});
  const state = await api(`/api/status?${query}`);
  if (generation !== refreshGeneration) return;
  $("login").hidden = true; $("controls").hidden = false;
  $("status").textContent = `${state.active_run ? "A run is active" : "Idle · no inference running"}. Secret file ${state.secret_file_present ? "present" : "not mounted"}. One worker; $${state.monthly_cap_microdollars / 1e6} monthly hosted cap.`;
  $("start").disabled = Boolean(state.active_run);
  if (runOffset >= state.total_runs && runOffset > 0) {
    runOffset = Math.max(0, Math.floor((state.total_runs - 1) / RUN_PAGE_SIZE) * RUN_PAGE_SIZE);
    return refresh();
  }
  $("runs").replaceChildren();
  for (const run of state.runs) {
    const row = node("div", undefined, "run");
    const button = node("button", `${run.run_id.slice(0, 8)} · ${run.status}`);
    button.type = "button";
    button.setAttribute("aria-pressed", String(run.run_id === selected));
    button.addEventListener("click", () => inspect(run.run_id).catch(error => message(error.message)));
    const label = node("p", `${conditionName(run.condition)} · ${run.provider === "fake" ? "offline" : "live"} · ${run.decisions || "—"} decisions`, "run-label");
    const date = node("p", `${run.created_at} UTC`, "muted");
    row.append(button, label, date); $("runs").append(row);
  }
  $("runs-page").textContent = state.total_runs ? `${runOffset + 1}–${Math.min(runOffset + RUN_PAGE_SIZE, state.total_runs)} of ${state.total_runs}` : "No runs";
  $("runs-prev").disabled = runOffset === 0;
  $("runs-next").disabled = runOffset + RUN_PAGE_SIZE >= state.total_runs;
  if (selected) await inspect(selected);
}
function updateOptions(id, values, firstLabel, extra = []) {
  const select = $(id), value = select.value;
  select.replaceChildren(new Option(firstLabel, ""), ...extra.map(([label, key]) => new Option(label, key)), ...values.map(v => new Option(v, v)));
  select.value = [...select.options].some(option => option.value === value) ? value : "";
}
async function inspect(id) {
  selected = id;
  const generation = ++inspectionGeneration;
  const run = await api(`/api/runs/${id}`);
  if (selected !== id || generation !== inspectionGeneration) return;
  const version = JSON.stringify([id, run.status, run.message, run.summary, run.attempts]);
  if (version === inspectionVersion) return;
  const changedRun = currentRun?.run_id !== id;
  inspectionVersion = version; currentRun = run;
  if (changedRun) {
    eventPage = 0; selectedDecision = null;
    $("agent-filter").value = ""; $("outcome-filter").value = "";
    $("decision-detail").hidden = true;
    $("observer-run-id").value = id;
  }
  $("inspector").hidden = false; $("inspection-empty").hidden = true;
  $("run-status").textContent = `${run.status}: ${run.message}`;
  $("run-meta").textContent = `${id} · ${conditionName(run.spec.condition || "baseline")} · ${run.spec.mode === "fake" ? "Synthetic fixture" : run.spec.model}`;
  const summary = run.summary || {};
  $("summary-cards").replaceChildren();
  for (const [label, value] of [
    ["Progress", `${summary.decisions || 0} / ${run.spec.decisions}`],
    [run.spec.mode === "fake" ? "Synthetic cost" : "Recorded cost", usd(summary.inference_cost_microdollars)],
    ["Invalid / rejected", `${summary.outcomes?.invalid_output || 0} / ${summary.outcomes?.rejected || 0}`],
    ["Unresolved attempts", String(summary.unresolved_attempts || 0)]]) {
    const card = node("div", undefined, "metric"); card.append(node("span", label), node("strong", value)); $("summary-cards").append(card);
  }
  $("outcomes").textContent = Object.entries(summary.outcomes || {}).map(([key, count]) => `${key}: ${count}`).join(" · ") || "No committed decisions yet.";
  $("summary").textContent = JSON.stringify({spec: run.spec, summary: run.summary}, null, 2);
  $("pause").disabled = !["running", "queued"].includes(run.status);
  $("resume").disabled = !["paused", "interrupted", "failed"].includes(run.status);
  $("revalidate").hidden = !run.can_revalidate;
  $("attempts").textContent = JSON.stringify(run.attempts, null, 2);
  $("diagnostics").textContent = JSON.stringify(run.diagnostics, null, 2);
  updateOptions("agent-filter", [...new Set(run.decisions.map(r => r.agent_id))].sort(), "All agents");
  updateOptions("outcome-filter", [...new Set(run.decisions.map(r => r.result.status))].sort(), "All outcomes", [["Rejected or invalid", "issues"]]);
  renderEvents();
  if (selectedDecision !== null) showDecision(selectedDecision);
  addCopyButtons();
}
function renderEvents() {
  if (!currentRun) return;
  const agent = $("agent-filter").value, outcome = $("outcome-filter").value;
  const records = currentRun.decisions.filter(r => (!agent || r.agent_id === agent) &&
    (!outcome || (outcome === "issues" ? ["rejected", "invalid_output"].includes(r.result.status) : r.result.status === outcome)));
  eventPage = Math.max(0, Math.min(eventPage, Math.ceil(records.length / EVENT_PAGE_SIZE) - 1));
  const start = eventPage * EVENT_PAGE_SIZE;
  $("events").replaceChildren();
  for (const record of records.slice(start, start + EVENT_PAGE_SIZE)) {
    const row = node("tr");
    const cell = node("td"); const button = node("button", String(record.decision_id), "turn-button");
    button.type = "button"; button.setAttribute("aria-label", `Inspect decision ${record.decision_id}`);
    button.addEventListener("click", () => showDecision(record.decision_id)); cell.append(button);
    row.append(cell, node("td", record.agent_id), node("td", `${record.proposal?.kind || "unparsed"} / ${record.result.status}`),
      node("td", record.state_after.location || record.state_after.residents?.find(r => r.id === record.agent_id)?.room || "—"),
      node("td", usd(record.inference_cost_microdollars)));
    $("events").append(row);
  }
  if (!records.length) { const row = node("tr"), cell = node("td", "No decisions match these filters."); cell.colSpan = 5; row.append(cell); $("events").append(row); }
  $("events-page").textContent = records.length ? `${start + 1}–${Math.min(start + EVENT_PAGE_SIZE, records.length)} of ${records.length}` : "0 decisions";
  $("events-prev").disabled = eventPage === 0;
  $("events-next").disabled = start + EVENT_PAGE_SIZE >= records.length;
}
function showDecision(id) {
  const record = currentRun?.decisions.find(r => r.decision_id === id);
  if (!record) return;
  if (selectedDecision !== id) document.querySelectorAll("#decision-detail details").forEach(el => { el.open = false; });
  selectedDecision = id;
  $("decision-detail").hidden = false;
  $("decision-title").textContent = `Decision ${id} · ${record.agent_id} · ${record.result.status}`;
  $("decision-description").textContent = record.result.reason || record.result.text || JSON.stringify(record.proposal);
  $("decision-context").textContent = JSON.stringify(record.context, null, 2);
  $("decision-output").textContent = JSON.stringify({proposal: record.proposal, output: record.provider_metadata?.output,
    finish_reason: record.provider_metadata?.finish_reason, usage: record.usage}, null, 2);
  $("decision-raw").textContent = JSON.stringify(record, null, 2);
  addCopyButtons();
}
for (const id of ["agent-filter", "outcome-filter"]) $(id).addEventListener("change", () => { eventPage = 0; renderEvents(); });
$("events-prev").addEventListener("click", () => { eventPage--; renderEvents(); });
$("events-next").addEventListener("click", () => { eventPage++; renderEvents(); });
$("runs-prev").addEventListener("click", () => { runOffset = Math.max(0, runOffset - RUN_PAGE_SIZE); refresh().catch(e => message(e.message)); });
$("runs-next").addEventListener("click", () => { runOffset += RUN_PAGE_SIZE; refresh().catch(e => message(e.message)); });
$("run-search").addEventListener("input", () => { clearTimeout(searchTimer); searchTimer = setTimeout(() => { runOffset = 0; refresh().catch(e => message(e.message)); }, 300); });
$("close-decision").addEventListener("click", () => { selectedDecision = null; $("decision-detail").hidden = true; });
$("close-inspector").addEventListener("click", () => {
  selected = null; currentRun = null; inspectionVersion = ""; selectedDecision = null;
  $("inspector").hidden = true; $("inspection-empty").hidden = false;
});
$("login-form").addEventListener("submit", async event => {
  event.preventDefault(); token = $("token").value.trim();
  try { await refresh(); sessionStorage.setItem("terrarium-control-token", token); $("token").value = ""; message(""); }
  catch (error) { message(error.message); }
});
$("world").addEventListener("change", () => {
  const shared = $("world").value === "shared-v1";
  $("decisions").max = shared ? "120" : "18";
  $("decisions").value = shared ? "18" : "6";
  $("close-route").disabled = !shared;
  $("condition").disabled = !shared;
  if (!shared) $("condition").value = "baseline";
  if (!shared) $("close-route").checked = false;
});
$("mode").addEventListener("change", () => {
  const paid = $("mode").value === "openrouter";
  $("paid-fields").hidden = !paid; $("start").textContent = paid ? "Start authorized paid run" : "Start offline test";
});
$("readiness").addEventListener("click", async () => {
  try { $("readiness-result").textContent = JSON.stringify(await api("/api/readiness", {}), null, 2); addCopyButtons(); }
  catch (error) { message(error.message); }
});
$("run-form").addEventListener("submit", async event => {
  event.preventDefault();
  const body = {condition: $("condition").value, world_version: $("world").value, close_route: $("close-route").checked, mode: $("mode").value, decisions: Number($("decisions").value),
    run_cap_microdollars: Math.round(Number($("budget").value) * 1e6), model: $("model").value.trim(),
    endpoint: $("endpoint").value.trim(), response_mode: $("response-mode").value,
    prompt_ceiling_per_million: Number($("input-price").value), completion_ceiling_per_million: Number($("output-price").value),
    max_output_tokens: Number($("output-tokens").value), authorize_paid: $("authorize").checked};
  try { const run = await api("/api/runs", body); selected = run.run_id; $("new-run").open = false; $("authorize").checked = false; message("Run submitted."); await refresh(); }
  catch (error) { message(error.message); }
});
$("pause").addEventListener("click", async () => {
  try { message((await api(`/api/runs/${selected}/pause`, {})).message); }
  catch (error) { message(error.message); }
});
$("resume").addEventListener("click", async () => {
  try {
    const id = selected;
    if (!id) return;
    const run = await api(`/api/runs/${id}`);
    if (selected !== id) { message("Selection changed. Review the selected run before resuming."); return; }
    if (run.spec.mode === "openrouter" && !confirm(`Resume this paid run under its original $${run.spec.run_cap_microdollars / 1e6} total allowance?`)) return;
    await api(`/api/runs/${id}/resume`, {}); message("Resume requested."); await refresh();
  } catch (error) { message(error.message); }
});
$("revalidate").addEventListener("click", async () => {
  try { message((await api(`/api/runs/${selected}/revalidate`, {})).message); await refresh(); }
  catch (error) { message(error.message); }
});
$("observer-mode").addEventListener("change", () => {
  $("observer-model-fields").hidden = $("observer-mode").value !== "model";
});
$("run-observer").addEventListener("click", async () => {
  const runId = $("observer-run-id").value.trim() || selected;
  if (!runId) { message("Enter a run ID or select a run from the list."); return; }
  const useModel = $("observer-mode").value === "model";
  if (useModel && !$("observer-authorize").checked) { message("Authorize the observer call first."); return; }
  $("run-observer").disabled = true;
  $("run-observer").textContent = "Running observer…";
  $("observer-result").hidden = true;
  message("Observer running…");
  try {
    const body = {run_id: runId, use_model: useModel, max_output_tokens: Number($("observer-tokens").value),
      model: "mistralai/mistral-small-3.2-24b-instruct", endpoint: "deepinfra/fp8", authorize_paid: $("observer-authorize").checked};
    const result = await api("/api/observer", body);
    $("observer-result").textContent = JSON.stringify(result, null, 2);
    $("observer-result").hidden = false;
    addCopyButtons();
    message("Observer completed.");
  } catch (error) { message(error.message); }
  finally {
    $("run-observer").disabled = false;
    $("run-observer").textContent = "Run observer";
  }
});
$("run-memory-comparison").addEventListener("click", async () => {
  if (!$("memory-authorize").checked) { message("Authorize the memory comparison first."); return; }
  $("run-memory-comparison").disabled = true;
  $("run-memory-comparison").textContent = "Running comparison…";
  $("memory-comparison-result").hidden = true;
  message("Memory comparison running… this may take several minutes.");
  try {
    const body = {decisions: Number($("memory-decisions").value), max_output_tokens: Number($("memory-tokens").value),
      model: "mistralai/mistral-small-3.2-24b-instruct", endpoint: "deepinfra/fp8", authorize_paid: true};
    const result = await api("/api/memory-comparison", body);
    $("memory-comparison-result").textContent = JSON.stringify(result, null, 2);
    $("memory-comparison-result").hidden = false;
    addCopyButtons();
    message("Memory comparison completed.");
  } catch (error) { message(error.message); }
  finally {
    $("run-memory-comparison").disabled = false;
    $("run-memory-comparison").textContent = "Run memory comparison";
  }
});
$("run-generational-pilot").addEventListener("click", async () => {
  if (!$("pilot-authorize").checked) { message("Authorize the generational pilot first."); return; }
  $("run-generational-pilot").disabled = true;
  $("run-generational-pilot").textContent = "Running pilot…";
  $("generational-pilot-result").hidden = true;
  message("Generational pilot running… this may take several minutes.");
  try {
    const body = {generations: Number($("pilot-generations").value),
      decisions_per_generation: Number($("pilot-decisions").value),
      max_output_tokens: Number($("pilot-tokens").value),
      model: "mistralai/mistral-small-3.2-24b-instruct", endpoint: "deepinfra/fp8", authorize_paid: true};
    const result = await api("/api/generational-pilot", body);
    $("generational-pilot-result").textContent = JSON.stringify(result, null, 2);
    $("generational-pilot-result").hidden = false;
    addCopyButtons();
    message("Generational pilot completed.");
  } catch (error) { message(error.message); }
  finally {
    $("run-generational-pilot").disabled = false;
    $("run-generational-pilot").textContent = "Run generational pilot";
  }
});
if (token) refresh().catch(error => message(error.message));
setInterval(() => { if (token && !$("controls").hidden && refreshPending === 0) refresh().catch(error => message(error.message)); }, 2000);
