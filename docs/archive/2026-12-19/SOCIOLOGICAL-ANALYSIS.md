> Historical document. Superseded by [the current plan](../../PLAN.md) and [current state](../../CURRENT-STATE.md). Retained for provenance; recommendations and deployment claims below are historical.

# Sociological Analysis: What Would Make This Work

**Date:** December 19, 2026  
**Role:** Sociologist and AI expert analysis  
**Purpose:** Recommend the most valuable mechanic based on project objectives

## The Project Objectives (From REQUIREMENTS.md)

1. **Observe autonomous LLM inhabitants over successive generations**
2. **Investigate whether measurable customs, hierarchy, resource management and institutions emerge**
3. **Expose real results through a narrative-first public website**
4. **Build a hands-on curriculum, emphasizing understanding over framework accumulation**

## The Research Question (From RESEARCH-QUESTIONS.md)

> "What information and behaviors persist through synchronized population replacement when the model and world rules are fixed, private context is reset, and only the world (including any permitted artifacts) crosses the boundary?"

**Primary outcome:** Transmission — executed, preregistered nontrivial actions consistent with accessible ancestral evidence.

## The Problem (Diagnosis)

### Why Agents Aren't Doing Anything Interesting

**Sociological principle:** Societies emerge from **constraint**, **interdependence**, and **meaning**.

The current world has:
- ❌ No constraint (unlimited strength, no survival pressure)
- ❌ No interdependence (agents don't need each other)
- ❌ No meaning (nothing to achieve, nothing to lose)

**Result:** Agents wander, talk, and do nothing. This is sociologically predictable.

### What Real Societies Have

1. **Scarcity** — Not enough resources for everyone
2. **Interdependence** — People need each other to survive
3. **Shared meaning** — Goals, values, beliefs that matter
4. **Institutions** — Rules, roles, traditions that persist
5. **Tension** — Reasons to cooperate AND compete

**The current world has none of these.**

## The Recommendation

### Add: **Shared Survival Pressure**

**The single most valuable mechanic is: agents must cooperate to survive, but resources are scarce.**

### Why This Is Most Valuable

#### 1. It Creates Interdependence (Sociological Foundation)

**Without interdependence:** Agents are isolated individuals. No society can form.

**With interdependence:** Agents need each other. Relationships form. Roles emerge. Society becomes possible.

**Human condition analogy:** Humans form societies because we can't survive alone. We need each other for food, shelter, protection, knowledge.

#### 2. It Creates Stakes (Meaning Emerges)

**Without stakes:** Nothing matters. Agents can do anything or nothing. No choices have consequences.

**With stakes:** Choices matter. Cooperation vs. competition. Sharing vs. hoarding. Legacy vs. selfishness.

**Human condition analogy:** Human meaning comes from constraint. We matter because we can suffer. We cooperate because we can't survive alone.

#### 3. It Enables All Other Mechanics

**Once survival pressure exists:**
- **Culture** can emerge (shared strategies, traditions for surviving)
- **Hierarchy** can emerge (some agents become leaders/experts)
- **Institutions** can emerge (rules for resource distribution)
- **Legacy** matters (knowledge about survival persists)
- **Conflict** is possible (competition for scarce resources)
- **Cooperation** is necessary (shared survival requires teamwork)

**It's the foundational mechanic that enables everything else.**

#### 4. It's Measurable (Research Value)

**You can measure:**
- Do agents cooperate or compete?
- Do they share resources or hoard?
- Do they develop strategies?
- Do they leave knowledge for others?
- Does survival improve with cooperation?

**This directly answers the research question:** What persists across generations? Survival knowledge? Cooperation strategies? Resource management?

#### 5. It's Narratively Compelling (Public Value)

**"Three people must survive together. Resources are scarce. They must decide: share or hoard? Cooperate or compete? What do they leave for those who come after?"**

**That's a story people understand and care about.**

## The Implementation

### Minimal Viable Survival Pressure

**Add one resource: Food**

**Mechanics:**
- Food is a finite resource in the world (e.g., 10 units total)
- Agents need food to survive (e.g., 1 food per 10 decisions)
- Food can be gathered, stored, shared, or hoarded
- If an agent runs out of food, they stall (functional death)
- Food can be recorded in messages ("I found food in room B")

**This creates:**
- **Scarcity** — Not enough food for everyone
- **Interdependence** — Agents must gather, share, or steal
- **Stakes** — Survival depends on choices
- **Legacy** — Knowledge about food locations persists
- **Tension** — Cooperation vs. competition

### What This Looks Like in Practice

**Generation 1:**
- Agent_1 finds food in room B
- Agent_2 finds food in room C
- Agent_3 finds nothing
- Do they share? Do they hoard? Do they leave messages?

**Generation 2:**
- New agents arrive
- They find messages: "Food is in room B" and "Food is in room C"
- Do they trust the messages? Do they verify? Do they act on them?
- Do they leave their own knowledge for the next generation?

**This is the research question in action:** Does ancestral knowledge improve survival?

## Why Not the Other Options

### Shared Goal (Build Shelter, Explore)
**Problem:** Goals can be achieved alone. Doesn't force interdependence.

### Shared Space (Limited Rooms)
**Problem:** Space is already limited (3 rooms). Not enough tension.

### Shared Resource Without Survival Pressure
**Problem:** If resources don't affect survival, there's no stakes. Agents can ignore them.

### Survival Pressure Without Scarcity
**Problem:** If resources are unlimited, there's no tension. Agents can gather forever.

**Survival pressure + scarcity = the sweet spot.**

## The Path Forward

### Step 1: Add Food Mechanic
- Add `food` field to world state
- Food is finite (10 units)
- Agents need food to survive (1 per 10 decisions)
- Food can be gathered, stored, shared

### Step 2: Test
- Run 120-decision simulation
- Observe: Do agents cooperate? Do they share? Do they leave knowledge?

### Step 3: Iterate
- If nothing interesting happens: adjust the mechanics
- If something interesting happens: add depth (roles, institutions, culture)

### Step 4: Make It Legible
- Generate a story from the run
- Highlight the key choices and outcomes
- Show what the agents learned (or didn't learn)

## The Vision

**You want to observe:**
- Relationships forming
- Societies emerging
- Culture developing
- Objects being left for ancestors
- War or cooperation arising

**To get that, you need:**
- **Survival pressure** (things that matter)
- **Scarcity** (reasons to compete AND cooperate)
- **Interdependence** (reasons to need each other)
- **Legacy** (reasons to remember)

**Food is the simplest mechanic that provides all four.**

## The Recommendation

**Add food. Add survival pressure. Add scarcity.**

**This is the most valuable mechanic because:**
1. It creates interdependence (sociological foundation)
2. It creates stakes (meaning emerges)
3. It enables all other mechanics (culture, hierarchy, institutions)
4. It's measurable (research value)
5. It's narratively compelling (public value)

**It's the smallest change that makes the biggest difference.**

---

**Status:** Recommendation complete. Ready to implement food mechanic.