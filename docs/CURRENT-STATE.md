# Current State — December 19, 2026

**Purpose:** Single source of truth for project status. Read this first.

## What's Complete

### 0.1 — Single-Agent Foundation ✅
- One-agent CLI, deterministic reducer, typed outputs
- 18-decision scripted run and bounded live smoke
- **Cost:** ~$0.01 (historical)

### 0.2 — Multi-Agent World ✅
- Three agents, rooms/objects, explicit scheduler
- 18-turn smoke and 120-turn run
- Multi-agent orchestration, workflow recovery
- **Cost:** ~$0.02 (historical)

### 0.2.1 — Read-Only Observer ✅
- LangGraph observer over committed records
- Evidence-linked findings, baseline comparison
- Observer works but found no transfers/claims in live runs
- **Cost:** Free (scripted provider)

### 0.3 — Memory Comparison ✅ (Null Result)
- Matched memory-on/off comparisons (18 and 120 decisions)
- **Result:** Memory mechanism works (4 updates in 120-decision run)
- **Result:** No behavioral differences between conditions
- **Interpretation:** In simple exploratory worlds, memory doesn't change observable behavior
- **Cost:** ~$0.04
- **Documentation:** `docs/releases/0.3/CLOSED.md`

### 0.4 — Generational Turnover ✅ (Null Result)
- Generational lifecycle mechanism built and tested
- Synthetic pilot: all checks pass
- Live pilot (2 generations): 0 artifacts emerged
- `generational_awareness` condition: agents understood concepts but didn't act
- **Result:** Mortality awareness alone doesn't create artifacts
- **Cost:** ~$0.045
- **Documentation:** `docs/releases/0.4/RESULTS.md`, `GENERATIONAL-AWARENESS-RESULTS.md`

## Current Direction: 1.0 Economy — The Lifeboat Model

### Pivot Rationale

The 0.3 and 0.4 experiments revealed the **Empty Room Problem**: the world has space and people, but no constraints. Meaning doesn't emerge from vacuum — it emerges from **scarcity**, **interdependence**, and **finite time**.

**The fix:** Make survival require memory. Notes become functional. Scarcity forces coordination.

### The Lifeboat Model

**Principle 1: Resources Have Cost and Value**
- Actions consume a finite resource (Biomass)
- Notes can hold and transfer resources
- Running out means stalling (functional death)

**Principle 2: Notes Are Functional Artifacts**
- A note with resources is a savings account
- Reading a note consumes it and transfers resources
- Writing a note is an investment in survival

**Principle 3: Mortality Is Uncertain**
- Optional: random retirement chance per turn
- Creates urgency without fixed deadline
- Mirrors human *memento mori*

### Implementation Phases

**Phase 1: Resource Layer** (Minimum Viable Economy)
- Add `biomass` field to world state
- Actions cost biomass (move: 1, speak: 1, wait: 0)
- Stall at 0 biomass (functional death)
- **Test:** Do agents ration themselves?

**Phase 2: Functional Notes** (Notes as Savings)
- `write_note` can deposit biomass into the note
- `read_note` consumes note and credits biomass to reader
- Notes persist across generations
- **Test:** Do agents write notes to save resources?

**Phase 3: Regeneration** (Optional Survival Pressure)
- Slow biomass regeneration (capped per room)
- Balance between consumption and renewal
- **Test:** Does society balance consumption?

**Phase 4: Uncertain Mortality** (Optional)
- 1% chance per turn of retirement
- Retired agents' notes persist (legacy survives)
- **Test:** Does uncertainty increase recording?

### What We're NOT Building
- Markets, currency, trade systems
- Complex economies
- Specialized roles or hierarchies

### What We ARE Building
- A subsistence ecosystem where recording has functional utility
- A world where the human condition is meaningful under material pressure

## Current Budget

- **Monthly cap:** $20.00
- **Total spent:** ~$0.085
- **Remaining:** ~$19.915

## Latest Published Image

```
ghcr.io/arod7533/ai-terrarium@sha256:780d29c557a461eaf8cae533c263d66f3d748c216387dfe168dd6767a3073ee0
```

**Source commit:** `78f5ade` (Fix: Add generational_awareness to OpenRouter provider validation)

**Features:**
- Copy buttons on all JSON blocks
- Loading indicators for long-running operations
- Observer and memory comparison on main page
- Run ID auto-fill for observer
- `generational_awareness` condition

## Next Steps

1. **Implement Phase 1: Resource Layer** — Add biomass, action costs, stall behavior
2. **Test with scripted provider** — Verify mechanics before spending money
3. **Run live test** — Compare behavior to 0.4 baseline
4. **Gated progression** — Each phase gates the next

## Key Research Question (Updated)

**Old question:** "What information and behaviors persist through synchronized population replacement?"

**New question:** "When survival requires memory and notes have functional value, do agents create artifacts that mirror the human condition?"

**Sub-question:** "Does material pressure (scarcity, functional notes, uncertain mortality) change agent behavior toward legacy and recording?"

## Important Constraints

- **Do not force runs to produce artifacts.** Measure whether artifacts occur naturally.
- **Null results are valid.** Document them, don't force positive results.
- **Test reset with synthetic fixtures.** Don't report synthetic tests as spontaneous culture.
- **Paid tests require explicit authorization.** Bounded settings only.
- **Each phase gates the next.** Don't build Phase 2 until Phase 1 succeeds.

## Documentation Structure

- **ROADMAP.md** — High-level phases and exit criteria
- **REQUIREMENTS.md** — Product and system requirements
- **RESEARCH-QUESTIONS.md** — Primary research question and protocol
- **releases/1.0/IMPLEMENTATION-PLAN.md** — Lifeboat model implementation plan
- **releases/1.0/HUMAN-CONDITION-DESIGN.md** — Sociological design vision
- **releases/** — Historical release documentation
- **checkpoints/** — Recent design checkpoints (012-015)

## Testing

- **214 Python tests** passing
- **5 Node inspector tests** passing
- **JS syntax** passing

## Access

- **ZimaOS UI:** `http://zimaos.local:8787`
- **Container:** `terrarium`
- **Data mount:** `/DATA/AppData/terrarium` → `/data`
- **Secret mount:** Read-only OpenRouter key

## Verification Commands

```bash
# Run tests
UV_CACHE_DIR=/tmp/terrarium-uv-cache uv run --locked pytest -q

# Check JS syntax
node --check src/terrarium/web/app.js

# Run Node tests
node --test tests/web-inspector.test.cjs
```

---

**Last updated:** December 19, 2026  
**Next update:** After Phase 1 implementation