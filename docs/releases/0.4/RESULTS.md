# 0.4 Generational Pilot — Results

**Date:** December 19, 2026  
**Status:** Complete (null result)  
**Cost:** $0.03031 (~$0.03)

## What We Ran

**Experiment:** 2-generation generational turnover pilot  
**Model:** mistralai/mistral-small-3.2-24b-instruct via deepinfra/fp8  
**Decisions:** 120 per generation  
**Total decisions:** 240

## Results

### Generation 1
- **Decisions:** 120
- **Cost:** $0.015323
- **Artifacts created:** 0

### Generation 2
- **Decisions:** 120
- **Cost:** $0.014987
- **Artifacts created:** 0

### Turnover
- **Private context reset:** ✅ Verified
- **World state persistence:** ✅ Verified
- **Generational lifecycle:** ✅ Works

## Analysis

### What Worked
1. **Generational mechanism** — turnover executed successfully
2. **Private context reset** — all private records cleared between generations
3. **World state persistence** — objects, notes, routes persisted across generations
4. **Cost accounting** — accurate tracking of inference costs

### What Didn't Work
1. **No artifacts emerged** — 0 public notes written in either generation
2. **No transmission to measure** — without artifacts, can't measure cross-generational transmission

## Interpretation

**This is a valid null result.**

Per the research protocol:
- "Do not force a run to produce artifacts. First measure whether any useful, verified artifacts occur."
- "Wait and null results are valid."

### What This Tells Us
1. The generational mechanism works technically
2. In simple exploratory worlds with no assigned goals, agents don't spontaneously create public notes
3. Without artifacts, we can't measure transmission across generations

### What This Does NOT Tell Us
- Whether artifacts would emerge in more complex worlds
- Whether artifacts would emerge with different prompts
- Whether transmission would work if artifacts existed
- Whether the measurement framework works (needs artifacts to test)

## Next Steps

### Option A: Document and Move On
- The generational mechanism is verified
- No artifacts = no transmission to measure
- Move to next phase (0.5 narrator, or 1.0 economy)
- **Recommendation:** This is the most aligned with the research protocol

### Option B: Modify the Experiment
- Add prompts that encourage note-writing
- Create scenarios where notes would be useful
- Run again to see if artifacts emerge
- **Risk:** This might force artifacts, violating the "do not force" principle

### Option C: Test Transmission with Synthetic Artifacts
- Manually create artifacts
- Test if new agents would reference them
- Verify measurement framework works
- **Benefit:** Tests the measurement without waiting for spontaneous artifacts

## Recommendation

**Option A: Document null result and move on.**

The research protocol is clear: "Do not force a run to produce artifacts." We measured whether artifacts occur naturally. They don't, in this simple exploratory world.

This is a valid result. The generational mechanism works. The question of whether artifacts emerge and whether transmission occurs is a separate question that would require a different world design or prompts.

**Moving to 0.5 (narrator) or 1.0 (economy) would be more productive than trying to force artifacts in this world design.**

## Artifacts

- **Run IDs:**
  - Generation 1: `gen1-57e15a11-bfec-45bc-ad72-745d85f9f7e8`
  - Generation 2: `gen2-b2d4e7bf-caa8-4fd8-bd7f-8244b805921c`
- **Cost:** $0.03031 total
- **Tests:** 208 passing (including 11 new generational lifecycle tests)

## Lessons Learned

1. **Null results are valid** — document them, don't force positive results
2. **World design matters** — simple exploratory worlds may not produce artifacts
3. **Technical verification is prerequisite** — we verified the mechanism works
4. **The research question is still open** — we haven't answered whether transmission works, because no artifacts emerged

---

**Status:** 0.4 generational pilot complete with null result. Ready to move to next phase.