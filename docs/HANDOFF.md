# Handoff — December 20, 2026

## Stopping point

Good stopping point: cleanup and diagnostic are published, Zima is updated and healthy, and the first live feasibility batch completed. Do not start new paid calls, feature expansion or deployment on resume.

Read [current state](CURRENT-STATE.md), [live result](results/delivery-live-01.md), then [the plan](PLAN.md). The result currently rests on operator-pasted terminal output; raw server evidence has not been downloaded or independently inspected.

## Verified/reported state

- Published/installed source `a8d2c65a4e9ed473384807eb80d84baaf1c2ded8`; [CI succeeded](https://github.com/arod7533/ai-terrarium/actions/runs/50624331412). Operator confirms matching source and healthy container.
- First live batch: 24 model calls, $0.002742. Informative successes 3/3. Controls all ended with resident_17, but their action sequences are not yet inspected.
- Last complete local validation: 272 Python tests, six Node tests, JS syntax and diff checks passed.
- Optional automatic updater is published, not installed. User can update manually. Zima UI rebuild failed for an unknown reason; existing Compose project/config update succeeded without changing mounts.
- No further paid experiment is authorized. Do not reuse or delete the existing live database.

## First task next session

Inspect the control courier actions read-only; document the result before proposing another experiment. The dedicated CLI ledger/report are not in the dashboard, and restricted inspection SSH only exposes dashboard status/run UUIDs. Admin SSH was unavailable. Do not bypass or broaden that key. Ask Tony to paste this command into Zima's terminal and return its short output:

```sh
sudo docker exec -i terrarium python - <<'PYTHON'
import json
import sqlite3
from pathlib import Path
report = json.loads(Path('/data/delivery-live-01.report.json').read_text())
with sqlite3.connect('file:/data/delivery-live-01.sqlite?mode=ro', uri=True) as db:
    for trial in report['trials']:
        if trial['informative']:
            continue
        print('PAIR', trial['pair'], 'CONTROL')
        rows = db.execute('SELECT record FROM decisions WHERE run_id=? ORDER BY decision_id', (trial['run_id'],))
        for (raw,) in rows:
            record = json.loads(raw)
            if record['agent_id'] != 'courier' or record['decision_id'] <= 6:
                continue
            print(json.dumps({'turn': record['decision_id'], 'action': record['proposal'],
                              'result': record['result'],
                              'previous_feedback': record['context']['previous_result']}))
PYTHON
```

Expected output: three headings and four courier decisions each; no credentials, schemas or full world dumps. Read results, actual give recipient/status, previous feedback, and final custody. Compare the prior note author (resident_17) with control choices as a hypothesis, not an established cause. A false evidence-linked score does not establish correct abstention.

## Operational notes

Container `terrarium`, private app `http://zimaos.local:8787`, persistent host data `/DATA/AppData/terrarium`. Existing Compose path `/var/lib/casaos/apps/compose-2a10b100fd90dbc8/docker-compose.yml`, project `compose-2a10b100fd90dbc8`. Secret remains mounted at `/run/secrets/openrouter_api_key`; never print or request its contents. Source fingerprint can disallow old hosted resume; histories remain inspectable.

The paid diagnostic is terminal-only and not wired into the UI. User prefers short explanations and readable summaries, not massive JSON or repeated speculative troubleshooting. Prioritize the course and bounded learning; do not restart broad society/economy planning.
