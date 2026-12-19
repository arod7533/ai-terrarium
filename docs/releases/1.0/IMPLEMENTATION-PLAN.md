# 1.0 Economy Implementation Plan — The Lifeboat Model

**Date:** December 19, 2026  
**Status:** Planning  
**Approach:** Minimal viable first, low risk, incremental testing  
**Goal:** Test whether the human condition analogy holds under material pressure

## Design Philosophy

**Sociological diagnosis:** The current world is an "Empty Room" — space and people, but no constraints. Meaning emerges from scarcity, interdependence, and finite time.

**The fix:** Make survival require memory. Notes become functional. Scarcity forces coordination. Uncertainty creates urgency.

**What we are NOT building:** Markets, currency, trade systems, complex economies.  
**What we ARE building:** A subsistence ecosystem where recording has functional utility.

## Core Design: The Lifeboat

### Principle 1: Resources Have Cost and Value
- Actions consume a finite resource (Biomass/Energy)
- Notes can hold and transfer resources
- Running out means stalling (functional death)

### Principle 2: Notes Are Functional Artifacts
- A note with resources inside is a savings account
- Reading a note consumes it and transfers its resources
- Writing a note is an investment in future survival

### Principle 3: Mortality Is Uncertain
- Optional: random retirement chance per turn
- Creates urgency without fixed deadline
- Mirrors human *memento mori*

## Implementation Phases

### Phase 1: Resource Layer (Minimum Viable Economy)

**Goal:** Add a finite resource that makes actions costly.

**Mechanics:**
- `biomass` field on world state (integer, starts at 100)
- `move` costs 1 biomass
- `speak` costs 1 biomass
- `wait` costs 0 biomass (resting is free but doesn't generate)
- When biomass reaches 0: agents can only `wait` (functional death/stall)
- Biomass does NOT regenerate in Phase 1 (tests pure scarcity)

**Changes:**
- `shared_world.py`: Add `biomass` to world state, deduct on actions
- `conditions.py`: Update prompts to mention resource consumption
- Tests: Verify resource deduction, stall behavior at 0

**Success criteria:**
- Agents ration themselves (fewer wasteful moves)
- Agents discover that waiting preserves resources
- No agents stall completely (they learn to conserve)

**Cost:** ~$0.015 per 120-decision test run

### Phase 2: Functional Notes (Notes as Savings)

**Goal:** Make notes functional artifacts that hold value.

**Mechanics:**
- `write_note` can include `deposit` field (biomass transferred to note)
- `read_note` consumes the note and credits its biomass to the reader
- Notes with 0 biomass are just text (no functional value)
- Notes persist in the world across generations

**Changes:**
- `shared_world.py`: Add biomass deposit/withdraw to note mechanics
- `conditions.py`: Update prompts to explain note-resource link
- Tests: Verify deposit, withdrawal, note consumption

**Success criteria:**
- Agents write notes to save resources for later
- Agents read notes to recover resources
- A "note economy" emerges (deposits, withdrawals, depletion)

**Cost:** ~$0.015 per 120-decision test run

### Phase 3: Regeneration (Optional Survival Pressure)

**Goal:** Add slow regeneration to prevent total collapse.

**Mechanics:**
- Biomass regenerates at a slow rate (e.g., +1 per turn per room)
- Regeneration is finite (capped per room)
- Creates a balance between consumption and renewal

**Changes:**
- `shared_world.py`: Add regeneration logic
- Tests: Verify regeneration cap, balance

**Success criteria:**
- Society survives without total collapse
- Agents learn to balance consumption and regeneration
- Sustainability emerges as a practical concern

### Phase 4: Uncertain Mortality (Optional)

**Goal:** Add random retirement chance to create urgency.

**Mechanics:**
- 1% chance per turn that an agent is retired (removed from world)
- Retired agents' notes persist (legacy survives)
- New agents can spawn to replace retired ones (generational turnover)

**Changes:**
- `shared_world.py`: Add random retirement logic
- `generations.py`: Integrate with existing turnover
- Tests: Verify retirement probability, note persistence

**Success criteria:**
- Agents write more notes when mortality is uncertain
- Notes become legacy artifacts (survive the author)
- Generational turnover feels meaningful

## Testing Strategy

### Scripted Testing (Free)
- Use `SharedFixtureProvider` to test resource mechanics
- Verify deduction, stall, regeneration logic
- No inference cost

### Live Testing (Bounded)
- Run 120-decision tests with each phase
- Compare behavior to previous runs (baseline)
- Measure: notes written, notes read, resource usage patterns

### Comparison Metrics
- **Before (0.4):** 0 notes written, 0 notes read, 89 moves, 30 speech
- **After Phase 1:** ? moves (should decrease with scarcity)
- **After Phase 2:** ? notes (should increase with functional value)
- **After Phase 4:** ? notes (should increase with uncertainty)

## What Success Looks Like

**Phase 1 success:** Agents conserve resources, avoid wasteful moves.  
**Phase 2 success:** Agents write notes to save resources, read notes to survive.  
**Phase 3 success:** Society balances consumption and regeneration.  
**Phase 4 success:** Agents create legacy artifacts under uncertainty.

**Overall success:** The human condition analogy holds — agents behave more like humans when the world provides material stakes.

## What Failure Looks Like

**Phase 1 failure:** Agents ignore resources and stall completely.  
**Phase 2 failure:** Agents still don't write notes even when notes are functional.  
**Phase 4 failure:** Uncertainty doesn't increase recording behavior.

**Overall failure:** The human condition analogy doesn't hold for this model — agents need stronger incentives or different world design.

## Risk Mitigation

1. **Start with Phase 1 only** — test before adding complexity
2. **Scripted testing first** — verify mechanics before spending money
3. **Bounded live runs** — 120 decisions, ~$0.015 per test
4. **Compare to baseline** — measure delta from 0.4 results
5. **Document null results** — if agents don't respond, that's data too

## Timeline

- **Phase 1:** Implement, test scripted, run live test
- **Phase 2:** Implement, test scripted, run live test
- **Phase 3:** Implement if Phase 1-2 show promise
- **Phase 4:** Implement if Phase 1-3 show promise

Each phase gates the next. We don't build Phase 2 until Phase 1 succeeds.

## Budget

- **Phase 1 live test:** ~$0.015
- **Phase 2 live test:** ~$0.015
- **Phase 3 live test:** ~$0.015
- **Phase 4 live test:** ~$0.015
- **Total if all phases succeed:** ~$0.06
- **Remaining budget:** ~$19.915

## Next Action

**Implement Phase 1: Resource Layer.**

This is the smallest step that changes the game from "Sandbox" to "Society." Everything else builds on it.