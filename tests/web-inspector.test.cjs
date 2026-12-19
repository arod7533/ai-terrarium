// Exercise actual inspector logic with a minimal DOM boundary; no network or packages.
const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
class Element {
  constructor(tag) { this.tag = tag; this.children = []; this.value = ''; this.hidden = false; this.textContent = ''; }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  get options() { return this.children; }
  setAttribute(key, value) { this[key] = value; }
  addEventListener(name, handler) { (this.listeners ||= {})[name] = handler; }
  set innerHTML(_) { throw new Error('Untrusted content must use textContent'); }
}
function setup() {
  const elements = new Map();
  const get = id => { if (!elements.has(id)) elements.set(id, new Element(id)); return elements.get(id); };
  let poll;
  const context = vm.createContext({
    document: {getElementById: get, createElement: tag => new Element(tag), querySelectorAll: () => []},
    sessionStorage: {getItem: () => ''}, setInterval: handler => { poll = handler; }, setTimeout, clearTimeout, URLSearchParams,
    Option: function(text, value) { const el = new Element('option'); el.textContent = text; el.value = value; return el; },
  });
  vm.runInContext(fs.readFileSync('src/terrarium/web/app.js', 'utf8'), context);
  return {context, get, poll: () => poll()};
}
function run(id, count = 120) {
  return {run_id: id, status: 'completed', message: 'Done', spec: {decisions: count, mode: 'fake'},
    summary: {decisions: count, outcomes: {waited: count}}, attempts: [], diagnostics: {},
    decisions: Array.from({length: count}, (_, i) => ({decision_id: i + 1,
      agent_id: `agent_${i % 3 + 1}`, result: {status: i === 12 ? 'rejected' : 'waited'},
      proposal: {kind: 'wait'}, state_after: {location: 'room_a'}, inference_cost_microdollars: 0,
      context: {text: '<img src=x onerror=alert(1)>'}}))};
}
test('120 decisions render 15 at a time; filters reset to a bounded page', () => {
  const {context, get} = setup(); context.fixture = run('a');
  vm.runInContext('currentRun = fixture; renderEvents()', context);
  assert.equal(get('events').children.length, 15);
  assert.equal(get('events-page').textContent, '1–15 of 120');
  vm.runInContext('eventPage = 7; renderEvents()', context);
  assert.equal(get('events-page').textContent, '106–120 of 120');
  assert.equal(get('events-next').disabled, true);
  get('outcome-filter').value = 'issues';
  vm.runInContext('renderEvents()', context);
  assert.equal(get('events').children.length, 1);
  assert.equal(get('events-page').textContent, '1–1 of 1');
  assert.equal(get('events').children[0].children[0].children[0].textContent, '13');
});
test('single decision details keep context text inert and support empty filters', () => {
  const {context, get} = setup(); context.fixture = run('a');
  vm.runInContext('currentRun = fixture; showDecision(1)', context);
  assert.match(get('decision-context').textContent, /<img src=x onerror=alert\(1\)>/);
  assert.equal(get('decision-detail').hidden, false);
  get('agent-filter').value = 'nonexistent';
  vm.runInContext('renderEvents()', context);
  assert.equal(get('events-page').textContent, '0 decisions');
  assert.equal(get('events-prev').disabled, true);
  assert.equal(get('events-next').disabled, true);
});
test('late response for an older run cannot replace the newer selection', async () => {
  const {context, get} = setup(); const pending = new Map();
  context.fetch = path => new Promise(resolve => pending.set(path, resolve));
  const a = vm.runInContext('inspect("a")', context);
  const b = vm.runInContext('inspect("b")', context);
  pending.get('/api/runs/b')({ok: true, json: async () => run('b', 3)}); await b;
  pending.get('/api/runs/a')({ok: true, json: async () => run('a', 18)}); await a;
  assert.match(get('run-meta').textContent, /^b /);
  assert.equal(get('events-page').textContent, '1–3 of 3');
});

test('resume cannot authorize one run then submit a different selection', async () => {
  const {context, get} = setup(); let resolveGet; const requests = [];
  context.fetch = (path, options) => {
    requests.push({path, method: options.method});
    return new Promise(resolve => { resolveGet = resolve; });
  };
  vm.runInContext('selected = "a"', context);
  const action = get('resume').listeners.click();
  vm.runInContext('selected = "b"', context);
  resolveGet({ok: true, json: async () => run('a', 3)});
  await action;
  assert.equal(requests.length, 1);
  assert.equal(requests[0].path, '/api/runs/a');
  assert.match(get('message').textContent, /Selection changed/);
});

test('slow polling does not supersede every pending response', async () => {
  const {context, get, poll} = setup(); let resolveStatus; let count = 0;
  context.fetch = () => { count++; return new Promise(resolve => { resolveStatus = resolve; }); };
  vm.runInContext('token = "fixture"', context);
  get('controls').hidden = false;
  const pending = vm.runInContext('refresh()', context);
  for (let i = 0; i < 10; i++) poll();
  assert.equal(count, 1);
  resolveStatus({ok: true, json: async () => ({active_run: null, secret_file_present: false,
    monthly_cap_microdollars: 20000000, total_runs: 0, runs: []})});
  await pending;
  assert.equal(get('runs-page').textContent, 'No runs');
  assert.equal(vm.runInContext('refreshPending', context), 0);
});

test('speech and messages render verbatim as inert text with actual local audience', () => {
  const {context, get} = setup(); context.fixture = run('speech', 3);
  Object.assign(context.fixture.decisions[0], {
    proposal: {kind: 'speak', text: '<img src=x onerror=alert(1)> I gave you food.'},
    result: {status: 'spoke', text: '<img src=x onerror=alert(1)> I gave you food.'},
    state_before: {residents: [{id: 'agent_1', room: 'a'}, {id: 'agent_2', room: 'a'}, {id: 'agent_3', room: 'b'}]}
  });
  Object.assign(context.fixture.decisions[1], {
    proposal: {kind: 'leave_message', object_id: 'object_1', text: 'Meet here'}, result: {status: 'written'}
  });
  vm.runInContext('currentRun = fixture; renderEvents()', context);
  const speech = get('events').children[0].children[2].children[1].textContent;
  assert.match(speech, /heard by agent_2/);
  assert.match(speech, /<img src=x onerror=alert\(1\)> I gave you food/);
  assert.doesNotMatch(speech, /agent_3/);
  assert.match(get('events').children[1].children[2].children[1].textContent, /Wrote on object_1: “Meet here”/);
  get('outcome-filter').value = 'communication';
  vm.runInContext('renderEvents()', context);
  assert.equal(get('events').children.length, 2);
  vm.runInContext('showDecision(1)', context);
  assert.equal(get('decision-description').textContent, speech);
});
