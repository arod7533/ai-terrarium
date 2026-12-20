> Historical document. Superseded by [the current plan](../../PLAN.md) and [current state](../../CURRENT-STATE.md). Retained for provenance; recommendations and deployment claims below are historical.

# Terrarium: The Objective

**Date:** December 19, 2026  
**Status:** Reset to basics

## The Objective

**Create the conditions for agents to develop relationships, societies, do interesting things, cultivate culture, leave objects for the ancestors, create war, etc.**

That's it. That's the goal.

## What We've Built So Far

### The Engine (Complete)
- ✅ Three agents in a shared world
- ✅ They can move, talk, pick up objects, give objects, leave messages
- ✅ They have finite strength (scarcity)
- ✅ They can leave messages for those who come after
- ✅ Generational turnover works
- ✅ Cost accounting works
- ✅ Web UI works

### The Problem
**The agents don't do anything interesting.**

They move around. They talk. They don't:
- Form relationships
- Develop cultures
- Leave meaningful artifacts
- Create conflict or cooperation
- Do anything that looks like "society"

## Why This Is Happening

### The World Is Too Simple

The current world has:
- No goals
- No roles
- No resources to gather (except strength)
- No threats
- No reason to cooperate or compete
- No reason to leave artifacts

**Agents in a world with no stakes don't do interesting things.**

### The Agents Are Too Free

The current prompt says:
> "No goal, reward, persona or role is assigned."

This is scientifically pure, but it produces boring results. Agents with no constraints and no incentives just... wander and talk.

**Real societies emerge from constraints, needs, and tensions.**

## What Would Make This Work

### Option 1: Add Stakes (Make Things Matter)

**Give agents reasons to care:**
- Resources they need to survive (food, water, shelter)
- Threats they need to overcome (predators, weather, scarcity)
- Goals they need to achieve (build something, explore, survive)

**Without stakes, nothing matters. With stakes, choices matter.**

### Option 2: Add Structure (Make Roles Emerge)

**Give agents different capabilities or needs:**
- Some agents are better at gathering
- Some are better at communicating
- Some are better at building

**Without structure, everyone does the same thing. With structure, specialization emerges.**

### Option 3: Add History (Make Legacy Matter)

**Make the world remember:**
- Messages from previous generations affect the current generation
- Objects left behind have value
- Knowledge accumulates across generations

**Without history, every generation starts over. With history, legacy matters.**

### Option 4: Add Tension (Make Conflict Possible)

**Give agents reasons to disagree:**
- Scarce resources
- Different strategies
- Miscommunication
- Competition for space or objects

**Without tension, there's no drama. With tension, there's story.**

## The Path Forward

### Step 1: Choose What Matters

**What kind of society do you want to observe?**

- A cooperative society (agents work together to survive)?
- A competitive society (agents compete for scarce resources)?
- A cultural society (agents develop traditions and artifacts)?
- A complex society (relationships, roles, institutions emerge)?

**The answer determines what mechanics to add.**

### Step 2: Add the Minimum Mechanics

**Don't build a complex economy. Build the smallest thing that creates interesting behavior.**

Examples:
- **For cooperation:** Shared goal that requires multiple agents
- **For competition:** Scarce resource that only some agents can have
- **For culture:** Messages that persist and influence later generations
- **For conflict:** Limited space or resources that agents must share

### Step 3: Test and Observe

**Run the simulation. Watch what happens. Iterate.**

- Do agents cooperate or compete?
- Do they form relationships?
- Do they leave meaningful artifacts?
- Does anything interesting emerge?

**If not, adjust the mechanics and try again.**

### Step 4: Make It Legible

**Once something interesting happens, make it visible.**

- Generate a story from the run
- Highlight the key moments
- Show what the agents chose to do (or not do)
- Make it shareable

## The Reset

### What We're Keeping
- The engine (world, agents, actions, strength, messages)
- The infrastructure (cost accounting, web UI, testing)
- The research questions (what emerges under constraints?)

### What We're Dropping
- The complex phase structure (Phase 1, 2, 3, 4)
- The jargon (Lifeboat, Human Condition, Story Layer)
- The assumption that we need to build everything at once

### What We're Focusing On
**The objective: create conditions for interesting society to emerge.**

## The Question

**What kind of interesting do you want to see?**

- Relationships?
- Culture?
- Conflict?
- Cooperation?
- Legacy?
- All of the above?

**The answer determines what we build next.**

## The Proposal

### Minimal Viable Society

**Add one thing that creates tension:**

**Option A: Shared Resource**
- One resource (food, water, energy) that agents need
- It's scarce — not enough for everyone
- Agents must decide: gather, share, or hoard

**Option B: Shared Goal**
- One goal that requires cooperation (build shelter, explore, survive)
- Agents must decide: work together or go it alone

**Option C: Shared Space**
- Limited space (rooms, objects) that agents must share
- Agents must decide: cooperate or compete

**Pick one. Add it. Test it. See what happens.**

### Then Iterate

**Based on what you observe:**
- Did anything interesting emerge?
- If yes: add more depth
- If no: adjust the mechanics

**Don't plan the whole society. Grow it incrementally.**

## The Vision

**You want to observe:**
- Agents developing relationships
- Societies forming
- Culture emerging
- Objects being left for ancestors
- War or cooperation arising

**To get that, you need:**
- Stakes (things that matter)
- Tension (reasons to disagree)
- History (reasons to remember)
- Structure (reasons to specialize)

**Start with one. Add the others as needed.**

## The Next Step (Updated)

**Food mechanics implemented. Scarcity created. Two runs complete.**

**Current status:** Agents recognize the problem (scarcity, starvation) and express willingness to help ("I have food, who needs it?"), but never follow through with action (0 food gives).

**Next experiment:** Force co-location (start all agents in same room) to remove the mechanical barrier to sharing. If agents still don't share when physically together, the problem is incentive or prompt clarity.

**Success criteria:** At least 1 actual food give (cooperation under pressure).

---

**Status:** Food mechanics implemented. Scarcity created. Two runs complete: agents recognize the problem and talk about sharing, but never act. Next: force co-location or add incentive to create actual cooperation.