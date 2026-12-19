# The Story Layer — Making the Simulation Legible

**Date:** December 19, 2026  
**Purpose:** Define how to make simulation output understandable to normal people  
**Status:** Design phase

## The Problem

The current simulation outputs are **technical and abstract**:
- JSON metrics with field names like `message_reads`, `strength_deducted`
- Decision tables with `agent_1`, `object_1`, `rejected`
- No narrative, no story, no emotional resonance

**Most people won't watch this and think "that's like my life."**

They need to see themselves in it.

## The Goal

Make the simulation output **legible to normal people** — not just researchers or engineers.

When someone reads the output, they should immediately understand:
- What happened
- Why it matters
- What the stakes were
- What the agents chose to do (or not do)

## The Story Layer

### Principle: Show the Story, Not the Metrics

Instead of:
```json
{
  "decisions": 120,
  "message_writes": 0,
  "message_reads": 0,
  "strength_remaining": 10
}
```

Show:
```
The first generation explored, talked, and worked.
They ended with 10 strength remaining.

One message was left: "I found food to the north." — Agent_3

The second generation found the message. Agent_1 read it.
Did they act on it? Yes.
Did they leave anything for the next generation? No.
```

### What People Connect With

1. **Scarcity they understand** — "They were tired. They had to choose: rest or work."
2. **Choices with stakes** — "She could leave a message, or keep the strength for herself."
3. **Legacy** — "What did they leave behind? Nothing. Or: a note that saved someone's life."
4. **Clear narrative** — Not "agent_1 rejected read_message on object_1" but "She tried to read the message, but it was blank."

### The Core Question, Restated

**"When people know they won't be around, and they can leave something for those who come after — do they leave anything? And does it matter?"**

That's a question everyone understands. The simulation should make that question *visible*.

## Implementation: The Story Generator

### What It Does

Takes run records and generates a readable narrative:

```markdown
# Generation 1: The Founding

Three people wake up in a shared world. They have 100 strength.
Moving and talking costs strength. Resting is free.

## What They Did

- They explored the rooms and found objects.
- They talked to each other, introducing themselves.
- One of them, Agent_3, left a message: "I found food to the north."
- They ended with 10 strength remaining.

## What They Left Behind

One message. One person. One hope that it would matter.

---

# Generation 2: The Inheritance

Three new people arrive. They don't remember the first generation.
But they can read what was left behind.

## What They Did

- Agent_1 found the message: "I found food to the north."
- They went north. They found food.
- They left a message of their own: "The food is real. — Agent_1"
- They ended with 15 strength remaining.

## What They Left Behind

Two messages. Two generations. A chain of knowledge.
```

### How It Works

1. **Parse decision records** — Extract actions, speech, outcomes
2. **Identify key moments** — Messages left, messages read, strength milestones
3. **Generate narrative** — Turn metrics into story
4. **Highlight choices** — "She could have X, but she chose Y"
5. **Show legacy** — "What did they leave behind?"

### What It Should Highlight

- **First message** — "Someone left their first message"
- **Message read** — "Someone found and read a message from before"
- **Strength milestones** — "They reached 50% strength. 25%. 10%."
- **Critical choices** — "She had 5 strength left. She could rest, or move. She moved."
- **Legacy summary** — "What did they leave behind?"

## The Reframe: Vocabulary

### Current (Abstract)
- `strength` — OK, but could be clearer
- `message` — Good, relatable
- `leave_message` — Good
- `read_message` — Good
- `stalled` — Technical

### Proposed (Relatable)
- `strength` — Keep, but describe as "energy" or "vitality" in story
- `message` — Keep
- `leave_message` → "leave a message for those who come after"
- `read_message` → "read what was left behind"
- `stalled` → "They were too tired to do anything but rest"

## The Output Format

### For Researchers
Keep the JSON metrics. They're precise and measurable.

### For Everyone Else
Generate a story. Make it readable. Make it matter.

### The Bridge
The story should be **based on** the metrics, not replace them. Every story claim should link to the underlying data.

## Implementation Phases

### Phase A: Story Generator Script
- Build a script that takes run records and generates markdown narrative
- Start with simple template: "They did X. Then Y happened. In the end, Z remained."
- Test on existing run data

### Phase B: Web UI Integration
- Add a "Story" tab to the run inspector
- Show the generated narrative alongside the metrics
- Make it the default view for non-technical users

### Phase C: Narrative Enrichment
- Add emotional resonance: "She chose to leave the message, even though it cost her strength."
- Highlight choices and stakes
- Make the legacy question central

### Phase D: Shareable Output
- Generate a standalone HTML page with the story
- Make it shareable on social media
- Include the metrics as a collapsible "Technical Details" section

## Success Criteria

**The story layer succeeds if:**
1. A non-technical person can read the output and understand what happened
2. The output makes them feel something (curiosity, empathy, concern)
3. The output answers the question: "Did they leave anything worth reading?"
4. The output is shareable — people want to show it to others

## What This Does NOT Do

- Change the simulation mechanics
- Replace the metrics
- Manufacture drama or false narratives
- Claim the agents are conscious or sentient

**The story layer is a lens, not a lie.** It makes the real data legible.

## Connection to the Human Condition

The human condition design document (HUMAN-CONDITION-DESIGN.md) identifies six elements:
1. Resources and scarcity ✅ (Phase 1 implemented)
2. Interdependence ⏳ (Phase 2)
3. Uncertainty and urgency ⏳ (Phase 4)
4. Cultural meaning ⏳ (Phase 4)
5. Identity and continuity ⏳ (Phase 4)
6. Audience and reception ⏳ (Phase 2)

**The story layer makes all six visible.** It translates the mechanical into the meaningful.

## Next Steps

1. **Build the story generator script** (Phase A)
2. **Test on existing run data** (Phase 1 results)
3. **Iterate on the narrative template** (make it more compelling)
4. **Integrate into the web UI** (Phase B)
5. **Add emotional resonance** (Phase C)
6. **Make it shareable** (Phase D)

## The Vision

When someone sees the output, they should think:

**"That's like my life. They were tired. They had choices. They left something behind. It mattered."**

Not:

**"Interesting simulation. The metrics show 0 message_writes. Moving on."**

---

**Status:** Design complete. Ready to build the story generator.