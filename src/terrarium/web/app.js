"use strict";
const $ = id => document.getElementById(id);
let token = sessionStorage.getItem("terrarium-control-token") || "";
let selected = null;
let inspectionVersion = "";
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
  const state = await api("/api/status");
  $("login").hidden = true; $("controls").hidden = false;
  $("status").textContent = `${state.active_run ? "A run is active" : "Idle · no inference running"}. Secret file ${state.secret_file_present ? "present" : "not mounted"}. One worker; $${state.monthly_cap_microdollars / 1e6} monthly hosted cap.`;
  $("start").disabled = Boolean(state.active_run);
  $("runs").replaceChildren();
  for (const run of state.runs) {
    const row = document.createElement("div"); row.className = "run";
    const button = document.createElement("button"); button.textContent = `${run.status} · ${run.run_id.slice(0, 8)} · ${run.created_at} UTC`;
    button.addEventListener("click", () => inspect(run.run_id).catch(error => message(error.message)));
    const detail = document.createElement("p"); detail.textContent = run.message;
    row.append(button, detail); $("runs").append(row);
  }
  if (selected) await inspect(selected);
}
async function inspect(id) {
  selected = id;
  const run = await api(`/api/runs/${id}`);
  const version = JSON.stringify([id, run.status, run.message, run.summary, run.attempts]);
  if (version === inspectionVersion) return;
  inspectionVersion = version;
  $("inspector").hidden = false;
  $("run-status").textContent = `${run.status}: ${run.message}`;
  $("summary").textContent = JSON.stringify(run.summary || {message: "No world decisions yet"}, null, 2);
  $("pause").disabled = !["running", "queued"].includes(run.status);
  $("resume").disabled = !["paused", "interrupted", "failed"].includes(run.status);
  $("revalidate").hidden = !run.can_revalidate;
  $("attempts").textContent = JSON.stringify(run.attempts, null, 2);
  $("diagnostics").textContent = JSON.stringify(run.diagnostics, null, 2);
  $("events").replaceChildren();
  for (const record of run.decisions) {
    const details = document.createElement("details");
    const summary = document.createElement("summary"); summary.textContent = `Decision ${record.decision_id} · ${record.result.status} · ${record.agent_id} · ${record.state_after.location || record.state_after.residents.find(r => r.id === record.agent_id).room}`;
    const pre = document.createElement("pre"); pre.textContent = JSON.stringify(record, null, 2);
    details.append(summary, pre); $("events").append(details);
  }
}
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
  try { $("readiness-result").textContent = JSON.stringify(await api("/api/readiness", {}), null, 2); }
  catch (error) { message(error.message); }
});
$("run-form").addEventListener("submit", async event => {
  event.preventDefault();
  const body = {condition: $("condition").value, world_version: $("world").value, close_route: $("close-route").checked, mode: $("mode").value, decisions: Number($("decisions").value),
    run_cap_microdollars: Math.round(Number($("budget").value) * 1e6), model: $("model").value.trim(),
    endpoint: $("endpoint").value.trim(), response_mode: $("response-mode").value,
    prompt_ceiling_per_million: Number($("input-price").value), completion_ceiling_per_million: Number($("output-price").value),
    max_output_tokens: Number($("output-tokens").value), authorize_paid: $("authorize").checked};
  try { const run = await api("/api/runs", body); selected = run.run_id; message("Run submitted."); await refresh(); }
  catch (error) { message(error.message); }
});
$("pause").addEventListener("click", async () => {
  try { message((await api(`/api/runs/${selected}/pause`, {})).message); }
  catch (error) { message(error.message); }
});
$("resume").addEventListener("click", async () => {
  try {
    const run = await api(`/api/runs/${selected}`);
    if (run.spec.mode === "openrouter" && !confirm(`Resume this paid run under its original $${run.spec.run_cap_microdollars / 1e6} total allowance?`)) return;
    await api(`/api/runs/${selected}/resume`, {}); message("Resume requested."); await refresh();
  } catch (error) { message(error.message); }
});
$("revalidate").addEventListener("click", async () => {
  try { message((await api(`/api/runs/${selected}/revalidate`, {})).message); await refresh(); }
  catch (error) { message(error.message); }
});
if (token) refresh().catch(error => message(error.message));
setInterval(() => { if (token && !$("controls").hidden) refresh().catch(error => message(error.message)); }, 2000);
