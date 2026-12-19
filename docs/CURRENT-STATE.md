# Current State — December 19, 2026

**Purpose:** Single source of truth for project status. Read this first.

## The Objective

**Create the conditions for agents to develop relationships, societies, interesting behavior, culture, ancestral artifacts, and conflict.** Full reasoning in `docs/THE-OBJECTIVE.md`.

## What's Built (the engine)

- 3 agents rotating turns through 3 rooms (a–b–c), 6 carry objects + **8 food objects**
- Actions: `move`, `wait`, `pick_up`, `drop`, `give`, `speak`, `leave_message`, `read_message`
- **Personal strength** (40 each): move/speak cost 1, at 0 you can only wait
- **Personal food level** (0–3, starts 3): drops 1 every 10 decisions
  - Holding food is eaten just-in-time, so holders never starve
  - At 0 you're starving: everything works except moving
  - Picking up or being given food while starving feeds you instantly — this is the rescue mechanic
  - **Food is finite (8 objects) and demand exceeds supply (12 needed)**: scarcity is intentional
  - Scattered 3/2/3 across rooms (room_a/room_b/room_c)
- Food persists across generations; whether one generation leaves any decides the next one's survival
- Generational turnover, cost accounting, web UI, run inspector, observer
- The room_b ↔ room_c route closes mid-run — the food-rich room gets cut off

## Why Food

The 0.3/0.4 experiments showed the **Empty Room problem**: agents with no stakes do nothing. Societies emerge from scarcity + interdependence + consequence. Food is the smallest mechanic that provides all three: some agents find it, others need it, giving it is the first act with real stakes. Analysis in `docs/SOCIOLOGICAL-ANALYSIS.md`, `docs/WHY-FOOD.md`, `docs/DEEP-EXPLANATION-FOOD.md`.

## Experiment History

| Release | Result | Cost |
|---|---|---|
| 0.1 single agent | Works | ~$0.01 |
| 0.2 multi-agent world | Works | ~$0.02 |
| 0.3 memory comparison | **Null** — memory works, changes nothing | ~$0.04 |
| 0.4 generational turnover | **Null** — mortality awareness alone creates no artifacts | ~$0.045 |
| 1.0 run `6fc4b606` (shared strength) | Strength 100→20, 1 message, 23 rejections | ~$0.015 |
| 1.0 run `d8572e50` (reframed) | Strength 100→10, 0 messages, 25 rejections | ~$0.015 |

Interpretation: passive, shared resources produce no behavior. That's why survival is now **personal** (per-agent strength and food) and **actionable** (food is objects; existing pick_up/give/drop act on it).

## Latest Published Image

```
ghcr.io/arod7533/ai-terrarium@sha256:1262c56ee1add88caf0af9d27118f0123b68d252224df663363b18c62e6a5911
```

**Source commit:** `130f8e0` (Reduce food supply to create scarcity)

## Experiment History (Updated)

| Release | Result | Cost |
|---|---|---|
| 0.1 single agent | Works | ~$0.01 |
| 0.2 multi-agent world | Works | ~$0.02 |
| 0.3 memory comparison | **Null** — memory works, changes nothing | ~$0.04 |
| 0.4 generational turnover | **Null** — mortality awareness alone creates no artifacts | ~$0.045 |
| 1.0 run `6fc4b606` (shared strength) | Strength 100→20, 1 message, 23 rejections | ~$0.015 |
| 1.0 run `d8572e50` (reframed) | Strength 100→10, 0 messages, 25 rejections | ~$0.015 |
| **1.0 run `2ba22dbf` (food, 12 supply)** | All food picked up, no starvation, no sharing | $0.0157 |
| **1.0 run `a25589d1` (food, 8 supply)** | **Everyone starved**, agents talked about sharing but never gave | $0.0156 |

**Key finding:** Scarcity works. Awareness works. **Action is missing.** Agents recognize the problem, express willingness to help, but never follow through with the `give` action.

## What's Next

1. **Force co-location** — start all agents in same room to remove mechanical barrier to sharing
2. **Measure:** first food give, starvation rejections, messages about food
3. If co-location doesn't create sharing: add explicit cooperation prompt or make giving rewarding
4. Tune dials (`FOOD_LAYOUT`, starting positions, incentive structure); iterate

Null results are valid. Do not force artifacts. Paid runs require explicit authorization.

## Budget

- **Monthly cap:** $20.00 · **Spent to date:** ~$0.15 · **Remaining:** ~$19.85

## Testing

- `uv run pytest -q` — Python suite (scripted, free)
- `node --check src/terrarium/web/app.js`
- `node --test tests/web-inspector.test.cjs`

## Access

- **ZimaOS UI:** `http://zimaos.local:8787` · **Container:** `terrarium`
- **Inspect runs:** `python3 scripts/inspect_terrarium.py latest --known-hosts /tmp/terrarium-known-hosts`

---

**Last updated:** December 19, 2026 — after two food runs; scarcity works, action is missing
