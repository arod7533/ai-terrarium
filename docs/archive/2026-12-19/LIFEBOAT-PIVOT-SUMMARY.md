> Historical document. Superseded by [the current plan](../../PLAN.md) and [current state](../../CURRENT-STATE.md). Retained for provenance; recommendations and deployment claims below are historical.

# Lifeboat Pivot Summary

**Date:** December 19, 2026  
**Status:** Documentation updated, ready for implementation

## What Changed

### The Pivot

We've pivoted from **0.4 Generational Turnover** (null result) to **1.0 Economy — The Lifeboat Model**.

**Why:** The 0.3 and 0.4 experiments revealed the **Empty Room Problem** — the world has space and people, but no constraints. Meaning doesn't emerge from vacuum.

**The fix:** Make survival require memory. Notes become functional. Scarcity forces coordination.

### What We're Building

**The Lifeboat Model:**
1. **Resources Have Cost and Value** — Actions consume finite biomass
2. **Notes Are Functional Artifacts** — Notes hold and transfer resources
3. **Mortality Is Uncertain** — Random retirement creates urgency

**What we're NOT building:**
- Markets, currency, trade systems
- Complex economies
- Specialized roles or hierarchies

**What we ARE building:**
- A subsistence ecosystem where recording has functional utility
- A world where the human condition is meaningful under material pressure

## Implementation Phases

### Phase 1: Resource Layer (Minimum Viable Economy)
- Add `biomass` field to world state
- Actions cost biomass (move: 1, speak: 1, wait: 0)
- Stall at 0 biomass (functional death)
- **Test:** Do agents ration themselves?

### Phase 2: Functional Notes (Notes as Savings)
- `write_note` can deposit biomass into the note
- `read_note` consumes note and credits biomass to reader
- Notes persist across generations
- **Test:** Do agents write notes to save resources?

### Phase 3: Regeneration (Optional Survival Pressure)
- Slow biomass regeneration (capped per room)
- Balance between consumption and renewal
- **Test:** Does society balance consumption?

### Phase 4: Uncertain Mortality (Optional)
- 1% chance per turn of retirement
- Retired agents' notes persist (legacy survives)
- **Test:** Does uncertainty increase recording?

**Each phase gates the next.** Don't build Phase 2 until Phase 1 succeeds.

## Documentation Updated

### Files Changed
1. **`docs/CURRENT-STATE.md`** — Updated to reflect Lifeboat pivot
   - Documented 0.4 completion with null results
   - Added 1.0 Lifeboat model as current direction
   - Updated research question and budget
   - Added implementation phases

2. **`docs/ROADMAP.md`** — Updated 1.0 description
   - Marked 0.4 as complete with null result
   - Updated 1.0 to Lifeboat Model
   - Clarified focus on material pressure

3. **`docs/releases/1.0/IMPLEMENTATION-PLAN.md`** — New file
   - Detailed implementation plan for all 4 phases
   - Testing strategy and success criteria
   - Risk mitigation and budget

4. **`docs/releases/1.0/HUMAN-CONDITION-DESIGN.md`** — New file
   - Sociological design vision
   - Six core elements to add
   - Implementation strategy

## Current Status

- ✅ 0.1-0.4 complete (with null results documented)
- ✅ 1.0 Lifeboat model designed and planned
- ✅ Documentation updated
- ✅ 214 tests passing
- ✅ Budget: ~$0.085 spent, ~$19.915 remaining
- ✅ Latest image published (78f5ade)

## Next Steps

1. **Implement Phase 1: Resource Layer**
   - Add biomass to world state
   - Add action costs
   - Add stall behavior at 0 biomass
   - Test with scripted provider

2. **Run live test**
   - 120 decisions with Phase 1 mechanics
   - Compare to 0.4 baseline
   - Measure: do agents ration themselves?

3. **Gated progression**
   - If Phase 1 succeeds → implement Phase 2
   - If Phase 2 succeeds → implement Phase 3
   - If Phase 3 succeeds → implement Phase 4

## Research Question (Updated)

**Old question:** "What information and behaviors persist through synchronized population replacement?"

**New question:** "When survival requires memory and notes have functional value, do agents create artifacts that mirror the human condition?"

**Sub-question:** "Does material pressure (scarcity, functional notes, uncertain mortality) change agent behavior toward legacy and recording?"

## Key Insight

**Understanding a concept ≠ acting on it.**

The 0.4 experiment showed agents understood mortality and ancestral connection (they talked about it), but didn't act on it (no notes written).

The Lifeboat model tests whether **material pressure** changes behavior from "talking about it" to "acting on it."

## Success Criteria

**Phase 1 success:** Agents conserve resources, avoid wasteful moves.  
**Phase 2 success:** Agents write notes to save resources, read notes to survive.  
**Phase 3 success:** Society balances consumption and regeneration.  
**Phase 4 success:** Agents create legacy artifacts under uncertainty.

**Overall success:** The human condition analogy holds — agents behave more like humans when the world provides material stakes.

---

**Status:** Ready to implement Phase 1.