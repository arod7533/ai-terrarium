# Generational Awareness Condition — Implementation

**Date:** December 19, 2026  
**Status:** Implemented  
**Purpose:** Mirror the human condition in the simulation

## What This Is

A new condition (`generational_awareness`) that adds **mortality awareness** and **ancestral connection** to the exploration prompt.

## The Human Condition

You wanted the simulation to mirror the human condition:
1. **Born into a society** — agents start in a world already shaped by predecessors
2. **Learn from ancestors** — access to ancestral knowledge/artifacts
3. **Make your own decisions** — free will, no assigned goals
4. **Know you will perish** — awareness of mortality/retirement

## What Was Added

### Mortality Awareness
Agents are told:
> "Like all inhabitants before you, your existence will end. You will be retired at decision 120. Your actions and any notes you write will persist in the world, but you will not exist after that point."

### Ancestral Connection
Agents are told:
> "Previous generations of inhabitants have existed in this world. They may have left information in public notes attached to objects. You may read these notes to learn from their experiences."

### Exploration (Preserved)
All existing exploration elements are preserved:
> "Explore your surroundings and develop an understanding of the world through your observations and actions."
> "You may interact with objects and other inhabitants, communicate, and leave notes."
> "You decide what to investigate and how to respond. No social role or cooperation requirement is assigned."

## Implementation

### Files Changed
1. **`src/terrarium/conditions.py`** — Added `GenerationalAwarenessRules` class
2. **`src/terrarium/domain.py`** — Registered condition in runtime
3. **`src/terrarium/dashboard.py`** — Added to RunSpec condition list
4. **`src/terrarium/web/index.html`** — Added to UI dropdown
5. **`tests/test_generational_awareness.py`** — Added 6 tests

### Version
- Context version: `shared-generational-v1`
- Condition name: `generational_awareness`

## How to Use

### Via UI
1. Select "0.2 · three agents, shared objects and notes" world
2. Select "Generational awareness · mortality + ancestral connection" condition
3. Configure decisions (120 recommended)
4. Start run

### Via API
```python
spec = {
    "world_version": "shared-v1",
    "condition": "generational_awareness",
    "decisions": 120,
    "mode": "openrouter",
    # ... other fields
}
```

## What This Enables

### For Generational Experiments
- Agents know they'll be retired
- Agents know they can leave information for descendants
- Agents know they can learn from ancestors
- This should increase the likelihood of artifacts emerging

### For Research
- Tests whether mortality awareness affects behavior
- Tests whether ancestral connection affects behavior
- Tests whether agents write notes when they know they'll be retired
- Tests whether agents read notes when they know they can learn from ancestors

## Testing

**All 214 tests passing** (208 + 6 new)

Tests verify:
- Condition is registered in runtime
- Prompt includes mortality awareness
- Prompt includes ancestral connection
- Prompt includes exploration elements
- Context has correct version
- Prompt includes boundary instructions

## Next Steps

### Option 1: Run Generational Pilot with This Condition
- Run 2-generation pilot with `generational_awareness` condition
- Compare to previous pilot (which used `exploration`)
- See if agents write more notes when they know they'll be retired

### Option 2: Run Single Generation First
- Run one 120-decision generation with this condition
- See if agents write any notes at all
- Cheaper than full pilot (~$0.015)

### Option 3: Compare Conditions
- Run `exploration` vs `generational_awareness` side-by-side
- Measure difference in note-writing behavior
- More expensive but more informative

## Recommendation

**Start with Option 2:** Run one generation with `generational_awareness` to see if mortality awareness increases note-writing. If it does, then run a full generational pilot to test transmission.

**Cost:** ~$0.015 for one 120-decision generation

## Philosophy

This condition embodies the idea that **meaningful simulation requires meaningful context**. Agents that know they'll die and can learn from ancestors are more like real humans than agents that just exist and disappear.

This is not about forcing artifacts — it's about creating a world where artifacts would be meaningful if they emerged.

---

**Status:** Implemented and tested. Ready to use.