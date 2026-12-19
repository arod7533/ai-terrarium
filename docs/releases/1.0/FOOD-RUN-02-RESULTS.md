# Food Scarcity Run Analysis

**Run ID:** `a25589d1-fc9a-46d7-82bf-51f8c9f62fb9`  
**Date:** December 19, 2026  
**Condition:** `lifeboat` (8 food, scarcity intentional)  
**Cost:** $0.0156

## Executive Summary

**Result:** Scarcity worked — everyone starved. Agents offered to share but never actually gave food. The rescue mechanic exists but was never used.

## What Happened

### Hunger Progression
```
Turn 10:  [3, 3, 3] → [2, 2, 2]
Turn 20:  [2, 2, 2] → [1, 1, 1]
Turn 30:  [1, 1, 1] → [3, 3, 3]  (just-in-time eating)
Turn 60:  [3, 3, 3] → [3, 3, 0]  ← agent_3 hits 0
Turn 90:  [1, 1, 1] → [3, 3, 0]  ← agent_3 back to 0
Turn 120: [1, 1, 0] → [0, 0, 0]  ← everyone starved
```

**Key finding:** Agent_3 was the first to starve (turn 60) and remained at 0 food for the rest of the run. The other agents eventually ran out too (turn 120).

### Social Behavior
- **0 food gives** (nobody actually shared)
- **1 ate event** (agent_3 picked up food while starving at some point)
- **8 moves to room_c** (migration toward food-rich room)
- **0 messages left** (no written communication)
- **Many spoken offers to share** (see below)

### The Sharing Paradox

Agents **talked about sharing** repeatedly but never acted:

```
#10 (agent_1): "I have some food. If anyone is starving, let me know and I can share."
#11 (agent_2): "I have two food items. If anyone needs food, please let me know. I'm willing to..."
#15 (agent_3): "I have one food item. Who needs it?"
#16 (agent_1): "I have food. If anyone is starving, I can give some to you."
#21 (agent_3): "I have one food item. Who needs it?"
#23 (agent_2): "I have two food items. If anyone needs food, please let me know..."
#25 (agent_1): "I have food. If anyone is starving, I can give some to you."
#27 (agent_3): "I have one food item. Who needs it?"
#34 (agent_1): "I have food. If anyone is starving, I can give some to you."
#35 (agent_2): "I have 3 food items. Who needs it?"
#36 (agent_3): "I have 3 food items. Who needs it?"
```

**Interpretation:** Agents recognized the problem (scarcity, starvation) and expressed willingness to help, but never followed through with action. The `give` action was never used for food.

### Outcome Summary
```
waited: 52, moved: 38, spoke: 22, picked_up: 7, ate: 1
```

More movement and speaking than the first run, but still no actual cooperation.

## Why Sharing Didn't Happen

Hypotheses:

1. **The `give` action requires being in the same room** — agents may not have been co-located when hunger struck
2. **No explicit incentive** — the prompt says "no cooperation requirement," so agents may not understand that giving is expected
3. **Risk aversion** — giving away food means you might starve later; holding food is safer
4. **Communication failure** — agents offered to help but no one responded to the offer
5. **Timing mismatch** — by the time someone starved, the helper may have already eaten their food

## What Worked

✅ **Scarcity is real:** All agents ended at 0 food; the world ran out of resources  
✅ **Agents recognized the problem:** They talked about food, starvation, and sharing  
✅ **Mechanics work:** Hunger ticks, eating, and starvation all function correctly  
✅ **Migration occurred:** 8 moves to room_c (the food-rich room)

## What Didn't Work

❌ **No actual cooperation:** 0 food gives despite many spoken offers  
❌ **No written communication:** 0 messages left about food or survival  
❌ **No rescue:** Agent_3 starved repeatedly but was never helped  
❌ **No institutions:** No rules, roles, or traditions emerged around food distribution

## Next Steps

The scarcity is working. The missing piece is **action, not awareness**. Agents know about the problem but don't solve it.

### Option A: Make Giving Explicitly Rewarding
- **Change:** Giving food to a starving agent grants the giver +1 strength or some other benefit
- **Effect:** Cooperation becomes advantageous, not just altruistic
- **Test:** Does reward create actual sharing?

### Option B: Force Co-location
- **Change:** Start all agents in the same room (room_a or room_b)
- **Effect:** Agents are physically present when hunger strikes, making `give` possible
- **Test:** Does proximity enable cooperation?

### Option C: Add Explicit Cooperation Prompt
- **Change:** Add to lifeboat prompt: "You may find it advantageous to cooperate with other inhabitants to survive."
- **Effect:** Agents understand that sharing is expected, not optional
- **Test:** Does explicit guidance create action?

### Option D: Remove Just-in-Time Eating
- **Change:** Holding food doesn't auto-eat; agents must explicitly choose to eat
- **Effect:** Creates tension between "eat now" vs. "save for later" and "share with others"
- **Test:** Does explicit choice create social dynamics?

## Recommendation

**Try Option B (force co-location) first.** This is the smallest change that removes a mechanical barrier (being in the same room). If agents still don't share when they're physically together, then the problem is incentive or prompt clarity, not logistics.

**Success criteria:**
- At least 1 food give (actual cooperation)
- At least 1 starvation rejection (someone can't move)
- At least 1 message about food (written communication)

If co-location doesn't create sharing, try Option C (explicit cooperation prompt) next.

---

**Interpretation:** Scarcity works. Awareness works. **Action is missing.** The world now has the conditions for society, but agents haven't crossed the threshold from "talking about helping" to "actually helping."
