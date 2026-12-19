# Lifeboat Phase 1 — Reframed Test Results

**Date:** December 19, 2026  
**Run ID:** `d8572e50-2f6e-450a-b935-0bb373c739c3`  
**Condition:** `lifeboat` (finite strength)  
**Cost:** $0.014668  
**Status:** Completed ✅

## Summary

**The reframed Lifeboat test confirms Phase 1 mechanics work, but agents still don't leave messages.**

### Key Metrics

| Metric | Value |
|--------|-------|
| **Decisions** | 120 |
| **Cost** | $0.014668 |
| **Strength** | 100 → 10 (90 consumed) |
| **Messages left** | 0 |
| **Messages read** | 0 |
| **Moves** | 52 |
| **Speech** | 38 |
| **Rejected** | 25 (all read_message on empty objects) |
| **Stalled** | 0 |

## What Changed vs. Previous Run

| | Previous (energy) | Reframed (strength) |
|---|---|---|
| **Resource** | 100 → 20 (80 consumed) | 100 → 10 (90 consumed) |
| **Moves** | 34 | 52 |
| **Speech** | 46 | 38 |
| **Messages left** | 0 | 0 |
| **Rejections** | 23 | 25 |

**Observation:** Agents moved more this time (52 vs 34), suggesting they may have been more active. But still no messages left.

## The Rejection Pattern

All 25 rejections are `read_message` on objects with no message:
- Agents tried to read messages from objects
- No messages existed (nobody left any)
- Same pattern as before: agents explore the message mechanic but find nothing

**This confirms:** Without functional messages (messages that hold something useful), the message mechanic is a dead end.

## Strength Mechanics

✅ **Strength field works** — starts at 100, ends at 10  
✅ **Deduction correct** — 90 strength consumed over 120 decisions  
✅ **No stalls** — agents never hit 0 strength  
✅ **Wait is free** — 3 waits consumed no strength  
✅ **Context includes strength info** — instructions mention "100 strength remaining"

### Energy Trajectory

- Steady decline from 100 → 10 over 120 decisions
- No sudden drops (no bugs in deduction)
- Agents never reached 0 (they naturally conserved enough)

## What This Tells Us

### Successes
1. ✅ Strength mechanics work correctly
2. ✅ Agents don't stall (they conserve enough)
3. ✅ No crashes or bugs
4. ✅ Reframe is complete (energy→strength, notes→messages)

### Concerns
1. ⚠️ **Still no messages left** — agents don't create artifacts
2. ⚠️ **No speech references to strength** — agents don't mention being tired or running out
3. ⚠️ **Same read_message loop** — agents try to read, find nothing, keep trying
4. ⚠️ **Reframe didn't change behavior** — the vocabulary change didn't affect agent actions

## The Core Issue

**The reframe made the terminology more relatable, but it didn't change the underlying incentive structure.**

Agents still don't leave messages because:
1. **Messages are free** — no cost to leave one, but also no benefit
2. **No reason to leave** — nothing gains from reading a message
3. **No audience** — agents don't know who will read their messages
4. **No urgency** — strength is finite but agents don't feel pressure

## What This Does NOT Tell Us

- Whether agents would leave messages if they were useful (Phase 2 not implemented)
- Whether the reframe would matter if messages held resources
- Whether uncertainty about strength would change behavior

## Next Steps

### Option A: Implement Phase 2 (Functional Messages)
- Make messages hold strength (leave_message can deposit strength)
- Make read_message consume the message and credit strength to reader
- This gives agents a reason to leave and read messages
- **Cost:** Implementation + ~$0.015 test

### Option B: Add Strength Awareness
- Make agents explicitly see their strength declining
- Add warnings when strength is low
- See if this changes behavior
- **Cost:** Implementation + ~$0.015 test

### Option C: Accept Phase 1 Results and Document
- Phase 1 mechanics work
- Reframe complete
- Behavior unchanged (no messages, no strength awareness)
- Move to Phase 2 where messages become useful
- **Cost:** Free (documentation only)

## Recommendation

**Option A: Implement Phase 2 (Functional Messages).**

Phase 1 proved the resource layer works. The reframe made the terminology relatable. But agents still don't leave messages because there's no reason to.

Phase 2 makes messages into savings accounts:
- Leaving a message with strength deposited helps the next person
- Reading a message recovers strength
- Failed reads still consume the turn (no free loops)

This directly tests the Lifeboat hypothesis: **do agents create artifacts when survival requires memory?**

## Cost Summary

- **This test:** $0.014668
- **Total spent today:** ~$0.12
- **Remaining budget:** ~$19.88

---

**Status:** Phase 1 verified with reframed terminology. Ready for Phase 2 implementation.