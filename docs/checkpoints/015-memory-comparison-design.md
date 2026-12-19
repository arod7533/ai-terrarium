# 0.3 Memory Comparison Design

**Phase:** 0.3  
**Date:** December 19, 2026  
**Status:** Design  

## Question

Does a private notebook change what agents actually do after earlier events scroll out of context?

## Independent variable

**Memory availability:** on vs off, with identical prompts and world state.

This isolates the mechanism. If memory-on vs memory-off shows no difference with identical prompts, memory isn't the bottleneck. If it shows difference, we can explore whether prompts matter.

## What we measure

### Primary measures (event-based)

1. **Action patterns:** move/pick_up/drop/give/speak/wait/read_note/write_note/update_private_record counts
2. **Note usage:** how many notes written, read, revised; note content references to earlier events
3. **Continuity claims:** speech that references earlier events ("as I said before", "remember when", "I already...")
4. **Object tracking:** do agents track objects they've seen before? Do they reference object states from earlier?
5. **Social references:** do agents reference each other's earlier actions or statements?

### Secondary measures

6. **Cost delta:** token usage difference between memory-on and memory-off
7. **Latency:** does memory add measurable latency?
8. **Failure modes:** what happens when memory is wrong, stale, or contradicted?

## What makes runs "matched"

1. **Same world state:** identical initial world (objects, rooms, agents)
2. **Same prompts:** identical instructions and context building
3. **Same model:** same model/route for both conditions
4. **Same decision limit:** same number of decisions
5. **Same fixture or live provider:** both use either scripted or same live provider

## Minimum viable evidence

**Phase 1 (scripted):** One matched pair (memory-on vs memory-off), 18 decisions each. Proves the comparison design works. Free.

**Phase 2 (live):** One matched pair, 18 decisions each. Bounded cost (~$0.01 per run). Real model behavior.

**Phase 3 (if needed):** Three matched pairs, 120 decisions each. More evidence, higher cost (~$0.15 per pair). Only if Phase 2 shows interesting differences.

## Failure modes to test

1. **Memory not used:** Agent has memory but doesn't reference it
2. **Memory misused:** Agent references incorrect or stale memory
3. **Memory overhead:** Memory adds cost without improving behavior
4. **Memory interference:** Memory prevents appropriate forgetting or adaptation
5. **Memory reveals private info:** Memory causes agents to reveal information they shouldn't

## Implementation approach

### New conditions

Add two new conditions to `conditions.py`:

1. **`memory_on`**: Exploration condition + private notebook enabled
2. **`memory_off`**: Exploration condition + private notebook disabled (explicitly remove update_private_record tool)

Both use identical prompts and world state. The only difference is memory availability.

### Measurement hooks

Add tracking to `shared_world.py` or a new `memory_metrics.py`:

1. Track when agents reference earlier events in speech
2. Track note write/read patterns
3. Track object state references
4. Compare patterns between memory-on and memory-off runs

### Comparison runner

Add `scripts/run_memory_comparison.py`:

1. Run matched pair (memory-on vs memory-off) with scripted provider
2. Generate comparison report
3. Show differences in action patterns, note usage, continuity claims

## Expected outcomes

**If memory doesn't matter:**
- Action patterns identical between conditions
- No continuity claims in either condition
- Document why: maybe 18 decisions is too short, or agents don't need memory

**If memory matters:**
- Memory-on shows more continuity claims, note references, object tracking
- Measure cost delta: is memory worth it?
- Identify what specific behaviors memory enables

**If mixed:**
- Memory enables some behaviors but not others
- Identify which conditions make memory useful
- May need different prompts or longer runs

## Next steps

1. Implement memory conditions in `conditions.py`
2. Add measurement tracking
3. Build comparison runner
4. Run scripted comparison (free)
5. Analyze results
6. If interesting: run live comparison (authorized)
7. Document findings and decide next phase

## What this does not establish

- Whether memory improves long-term behavior (18 decisions may be too short)
- Whether memory works across generations (0.4 scope)
- Whether memory prevents hallucination or improves accuracy (needs eval set)
- Production readiness or adoption