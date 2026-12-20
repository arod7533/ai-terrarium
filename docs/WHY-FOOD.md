> Historical scope/design reference. Current priorities and authorization are defined by [PLAN.md](PLAN.md). Original status and recommendations below may be superseded.

# Why Food? Alternatives Considered

**Date:** December 19, 2026  
**Purpose:** Explain the choice of food as the survival pressure mechanic

## The Question

**Why food? What are the alternatives? Why is food the best choice?**

## The Criteria

The mechanic must:
1. **Create interdependence** — Agents need each other
2. **Create stakes** — Choices have consequences
3. **Enable other mechanics** — Culture, hierarchy, institutions can emerge
4. **Be measurable** — We can observe and measure outcomes
5. **Be narratively compelling** — People understand and care
6. **Be simple** — Minimal implementation complexity
7. **Fit the research question** — Answers "what persists across generations?"

## Alternatives Considered

### Alternative 1: Water

**Mechanic:** Agents need water to survive. Water is scarce.

**Pros:**
- Universal survival need (everyone understands)
- Creates interdependence (must share or find water)
- Simple to implement

**Cons:**
- Very similar to food (no advantage)
- Water is often "free" in nature (rivers, rain) — less tension
- Doesn't naturally create storage/sharing mechanics

**Verdict:** Same as food, but less natural for storage/sharing mechanics.

---

### Alternative 2: Energy/Power

**Mechanic:** Agents need energy to act. Energy is scarce.

**Pros:**
- Already partially implemented (strength)
- Universal need

**Cons:**
- Already exists as "strength" — redundant
- Energy is abstract, not as relatable as food
- Doesn't naturally create storage/sharing mechanics (energy is spent, not stored)

**Verdict:** Redundant with existing strength mechanic. Less relatable.

---

### Alternative 3: Shelter/Safety

**Mechanic:** Agents need shelter to survive. Shelter is scarce.

**Pros:**
- Creates interdependence (must build or share shelter)
- Enables cooperation (building together)
- Creates legacy (shelter persists)

**Cons:**
- More complex to implement (building mechanics, shelter states)
- Less immediately relatable than food
- Slower to create tension (shelter takes time to build)

**Verdict:** Good for later phases, but too complex for initial implementation.

---

### Alternative 4: Information/Knowledge

**Mechanic:** Agents need knowledge to survive. Knowledge is scarce.

**Pros:**
- Directly fits research question (transmission across generations)
- Enables culture (shared knowledge)
- Creates legacy (knowledge persists)

**Cons:**
- Too abstract — agents don't "need" knowledge to survive in a visceral way
- Hard to measure (what counts as "knowledge"?)
- Doesn't create immediate tension (knowledge is nice to have, not essential)

**Verdict:** Good as a secondary mechanic, but not as primary survival pressure.

---

### Alternative 5: Territory/Space

**Mechanic:** Agents need territory to survive. Territory is scarce.

**Pros:**
- Creates competition (limited space)
- Enables hierarchy (who controls what)
- Creates conflict (territorial disputes)

**Cons:**
- Already partially exists (3 rooms, limited space)
- Doesn't create interdependence as naturally (agents can survive alone in a room)
- More likely to create pure conflict than cooperation

**Verdict:** Good for creating conflict, but doesn't force cooperation as much as food.

---

### Alternative 6: Tools/Objects

**Mechanic:** Agents need tools to survive. Tools are scarce.

**Pros:**
- Already partially exists (6 objects)
- Enables specialization (who has what tools)
- Creates trade/gift mechanics

**Cons:**
- Objects already exist, but agents don't need them
- Adding "need" to objects is artificial
- Doesn't create the same visceral survival pressure as food

**Verdict:** Objects exist, but making them essential is less natural than food.

---

### Alternative 7: Social Bonds/Relationships

**Mechanic:** Agents need social bonds to survive. Isolation is harmful.

**Pros:**
- Directly creates relationships
- Enables culture (shared norms)
- Creates interdependence

**Cons:**
- Very hard to implement (how do you measure "social bonds"?)
- Abstract — agents don't "feel" isolation in the current model
- Doesn't create immediate tension

**Verdict:** Too abstract and hard to implement for initial phase.

---

### Alternative 8: Threat/Danger

**Mechanic:** Agents face threats (predators, weather, disease). They must cooperate to survive.

**Pros:**
- Creates urgency
- Forces cooperation
- Enables hierarchy (protectors, leaders)

**Cons:**
- Complex to implement (threat mechanics, combat, defense)
- Can create pure conflict without cooperation
- Less natural for LLM agents (they don't "fear" threats)

**Verdict:** Good for later phases, but too complex for initial implementation.

---

## Why Food Wins

### 1. Universal Understanding

**Everyone understands food.** Everyone needs food. Food scarcity is immediately relatable.

**No explanation needed:** "They were hungry. There wasn't enough food. They had to decide: share or hoard?"

### 2. Natural Interdependence

**Food naturally creates interdependence:**
- Some agents find food, others don't
- Food can be shared or hoarded
- Survival requires cooperation (or theft)

**This is how real human societies work:** Food scarcity drove agriculture, trade, cooperation, and conflict.

### 3. Simple Implementation

**Food is simple:**
- One resource (food)
- Finite quantity (10 units)
- Simple consumption (1 per 10 decisions)
- Simple actions (gather, store, share)

**No complex mechanics needed.** No building, no combat, no trade systems.

### 4. Enables All Other Mechanics

**Once food exists:**
- **Culture** can emerge (shared food-gathering strategies)
- **Hierarchy** can emerge (those who control food become leaders)
- **Institutions** can emerge (rules for food distribution)
- **Legacy** matters (knowledge about food locations persists)
- **Conflict** is possible (competition for food)
- **Cooperation** is necessary (shared survival requires teamwork)

**Food is the foundational mechanic.**

### 5. Fits the Research Question

**The research question:** "What information and behaviors persist through synchronized population replacement?"

**With food:**
- **Transmission:** Do later generations learn about food locations from ancestral messages?
- **Accumulation:** Does food knowledge build across generations?
- **Error inheritance:** Do false claims about food propagate?
- **Culture:** Do food-sharing traditions emerge?

**Food directly answers the research question.**

### 6. Narratively Compelling

**"Three people must survive. Food is scarce. They must decide: share or hoard? Cooperate or compete? What do they leave for those who come after?"**

**That's a story people understand and care about.**

### 7. Measurable

**You can measure:**
- Food gathered (per agent, per generation)
- Food shared vs. hoarded
- Food knowledge transmitted (messages about food)
- Survival rates (who stalls, who survives)
- Cooperation vs. competition (food sharing patterns)

**Clear metrics, clear outcomes.**

## The Choice

**Food is the best choice because:**
1. ✅ Universal understanding (everyone gets it)
2. ✅ Natural interdependence (forces cooperation)
3. ✅ Simple implementation (minimal complexity)
4. ✅ Enables all other mechanics (culture, hierarchy, institutions)
5. ✅ Fits research question (transmission, accumulation)
6. ✅ Narratively compelling (people care)
7. ✅ Measurable (clear metrics)

**It's the smallest mechanic with the biggest impact.**

## The Trade-Offs

### What Food Doesn't Do

- **Doesn't create hierarchy directly** (but enables it)
- **Doesn't create culture directly** (but enables it)
- **Doesn't create conflict directly** (but enables it)

**Food is the foundation, not the whole society.**

### What Food Requires Later

- **Storage mechanics** (how food is kept)
- **Sharing mechanics** (how food is transferred)
- **Gathering mechanics** (how food is found)
- **Consumption mechanics** (how food is used)

**These can be added incrementally.**

## The Recommendation

**Start with food. Add depth later.**

**Don't build the whole society at once.** Build the foundation, then grow from there.

**Food is the smallest thing that makes the biggest difference.**

---

**Status:** Choice explained. Ready to implement if approved.