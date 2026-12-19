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

## What's In Progress

### 0.4 — Generational Turnover 🔄
- **Synthetic pilot:** Complete ✅ (verified lifecycle mechanism)
- **Live pilot:** Ready to build (2 generations, ~$0.12)
- **Full study:** Pending live pilot results (5 generations, ~$5.70)
- **Documentation:** `docs/releases/0.4/PLANNING-SUMMARY.md`

## Current Budget

- **Monthly cap:** $20.00
- **Total spent:** ~$0.04
- **Remaining:** ~$19.96

## Latest Published Image

```
ghcr.io/arod7533/ai-terrarium@sha256:d65c09d06a9b3913a98caa56fbede2a5ab6d3e1e359587ca9e48412764e79d49
```

**Source commit:** `7749648ff51f8b04be99b877fdf49f08717dc588`

**Features:**
- Copy buttons on all JSON blocks
- Loading indicators for long-running operations
- Observer and memory comparison on main page
- Run ID auto-fill for observer

## Next Steps

1. **Build live pilot script** for 0.4 (2 generations, ~$0.12)
2. **Run live pilot** and analyze results
3. **Decide:** Proceed to full study or document null result?

## Key Research Question

**"What information and behaviors persist through synchronized population replacement when the model and world rules are fixed, private context is reset, and only the world (including any permitted artifacts) crosses the boundary?"**

**Sub-question:** "Does access to ancestral artifacts improve evidence-linked behavior across generations relative to controls?"

## Important Constraints

- **Do not force runs to produce artifacts.** Measure whether artifacts occur naturally.
- **Null results are valid.** Document them, don't force positive results.
- **Test reset with synthetic fixtures.** Don't report synthetic tests as spontaneous culture.
- **Paid tests require explicit authorization.** Bounded settings only.

## Documentation Structure

- **ROADMAP.md** — High-level phases and exit criteria
- **REQUIREMENTS.md** — Product and system requirements
- **RESEARCH-QUESTIONS.md** — Primary research question and protocol
- **releases/** — Historical release documentation
- **checkpoints/** — Recent design checkpoints (012-015)

## Testing

- **197 Python tests** passing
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
**Next update:** After 0.4 live pilot results