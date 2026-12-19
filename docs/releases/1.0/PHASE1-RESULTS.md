# Lifeboat Phase 1 — First Live Test Results

**Date:** December 19, 2026  
**Run ID:** `6fc4b606-5280-4b3a-b555-6c6e0e971035`  
**Condition:** `lifeboat` (finite energy)  
**Cost:** $0.014759  
**Status:** Completed ✅

## Summary

**The Lifeboat resource layer works.** Energy is deducted correctly, agents never stalled, and behavior differs from previous conditions.

### Key Metrics

| Metric | Lifeboat (this run) | Previous (generational_awareness) |
|--------|---------------------|-----------------------------------|
| **Decisions** | 120 | 120 |
| **Cost** | $0.014759 | $0.014747 |
| **Notes written** | 1 | 0 |
| **Notes read** | 0 | 0 |
| **Moves** | 34 | 89 |
| **Speech** | 46 | 30 |
| **Picked up** | 5 | 0 |
| **Dropped** | 1 | 0 |
| **Waits** | 9 | 1 |
| **Rejected** | 23 | 0 |
| **Invalid** | 1 | 0 |
| **Final energy** | 20 | — |

## Energy Mechanics Verification

✅ **Energy field works** — starts at 100, ends at 20  
✅ **Deduction correct** — 80 energy consumed over 120 decisions  
✅ **No stalls** — agents never hit 0 energy  
✅ **Wait is free** — 9 waits consumed no energy  
✅ **Context includes energy info** — instructions mention "100 energy remaining"

### Energy Trajectory

- Steady decline from 100 → 20 over 120 decisions
- No sudden drops (no bugs in deduction)
- Agents never reached 0 (they naturally conserved enough)

## Behavior Changes

### What Changed vs. Previous Runs

1. **More speech, fewer moves**
   - Previous: 89 moves, 30 speech
   - Lifeboat: 34 moves, 46 speech
   - **Interpretation:** Agents may be learning that moving costs energy while speaking also costs energy but achieves social goals. Or they're just more talkative.

2. **Object interaction emerged**
   - Previous: 0 pickups, 0 drops
   - Lifeboat: 5 pickups, 1 drop
   - **Interpretation:** Agents are engaging with objects more. This could be because energy scarcity makes them more deliberate, or just variance.

3. **A note was written**
   - Previous: 0 notes
   - Lifeboat: 1 note (agent_3, decision 108: "This note is a test. I'm curious if anyone else can read it.")
   - **Interpretation:** First artifact! But it's a test note, not a legacy artifact.

4. **Rejections appeared**
   - Previous: 0 rejections
   - Lifeboat: 23 rejections (22 read_note on empty objects, 1 pick_up wrong location, 1 invalid)
   - **Interpretation:** Agents are trying to read notes that don't exist. This suggests they're exploring the note mechanic but finding nothing.

## The Read_note Loop

Agent_1 got stuck in a loop: decisions 76, 79, 82, 85, 88, 91, 94, 97, 100, 103, 106, 109, 112, 115, 118 — all `read_note` on `object_1` (which it was holding), all rejected with "Object has no note".

**Why this happened:**
- Agent_1 picked up object_1 at decision 43
- Object_1 has no note
- Agent_1 kept trying to read it anyway
- Each attempt cost 0 energy (read_note doesn't cost energy in Phase 1)
- Agent never learned from the rejections

**This is a Phase 1 limitation:** read_note is free, so there's no penalty for repeated failed attempts.

## What This Tells Us

### Successes
1. ✅ Energy mechanics work correctly
2. ✅ Agents don't stall (they conserve enough)
3. ✅ Object interaction increased (5 pickups vs 0 before)
4. ✅ First note written (artifact emerged!)
5. ✅ No crashes or bugs

### Concerns
1. ⚠️ Agent_1's read_note loop shows agents don't learn from rejections
2. ⚠️ The note written is a "test" note, not a legacy artifact
3. ⚠️ No evidence agents are rationing energy *because* of scarcity (they just happened to conserve)
4. ⚠️ Speech increased but we don't know if it's strategic or just variance

## What This Does NOT Tell Us

- Whether energy scarcity *caused* the behavior changes (single run, no control)
- Whether agents understand they're running out of energy (no speech references energy)
- Whether notes would become useful if they held resources (Phase 2 not implemented yet)
- Whether the read_note loop would break if read_note cost energy

## Next Steps

### Option A: Run Again (Variance Check)
- Run another 120-decision Lifeboat test
- See if the patterns repeat or if this was variance
- **Cost:** ~$0.015

### Option B: Implement Phase 2 (Functional Notes)
- Make notes hold energy (write_note can deposit energy)
- Make read_note consume the note and credit energy
- This would make the read_note loop costly (failed reads waste the attempt)
- **Cost:** Implementation + ~$0.015 test

### Option C: Add Energy Awareness
- Make agents explicitly see their energy declining
- Add warnings when energy is low
- See if this changes behavior
- **Cost:** Implementation + ~$0.015 test

### Option D: Accept Phase 1 Results and Document
- Phase 1 mechanics work
- Behavior changes are suggestive but not conclusive
- Move to Phase 2 where notes become functional
- **Cost:** Free (documentation only)

## Recommendation

**Option B: Implement Phase 2 (Functional Notes).**

Phase 1 proved the resource layer works. The read_note loop shows that without functional notes, the note mechanic is just a dead end. Phase 2 makes notes into savings accounts, which:
1. Gives agents a reason to write notes (deposit energy)
2. Gives agents a reason to read notes (recover energy)
3. Makes the read_note loop costly (failed reads still consume the turn)
4. Tests whether agents create artifacts when they're useful

This is the natural next step and directly tests the Lifeboat hypothesis: **do agents create artifacts when survival requires memory?**

## Cost Summary

- **This test:** $0.014759
- **Total spent today:** ~$0.10
- **Remaining budget:** ~$19.90

---

**Status:** Phase 1 verified. Ready for Phase 2 implementation.