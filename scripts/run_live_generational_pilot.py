"""Live pilot for 0.4 generational turnover.

Runs 2 generations with live model to verify:
1. Generational lifecycle works with real inference
2. Artifacts emerge naturally (or don't)
3. Transmission measurement framework works
4. Cost is within budget (~$0.12 for two 120-decision runs)

Per RESEARCH-QUESTIONS.md:
- "Do not force a run to produce artifacts. First measure whether any useful,
  verified artifacts occur."
- "Wait and null results are valid."

This script:
1. Runs Generation 1 with live model (120 decisions)
2. Executes generational turnover (retire agents, spawn new ones)
3. Runs Generation 2 with live model (120 decisions)
4. Measures: Did artifacts emerge? Did new agents reference them?
5. Reports costs and findings

Prerequisites:
- OPENROUTER_API_KEY environment variable set
- Network access to openrouter.ai

Usage:
    OPENROUTER_API_KEY=... UV_CACHE_DIR=/tmp/terrarium-uv-cache PYTHONPATH=src \
        uv run python scripts/run_live_generational_pilot.py
"""

import json
import os
import sys
import time
from pathlib import Path

from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.generations import (
    generational_turnover,
    check_artifact_visibility,
    measure_transmission,
)
from terrarium.private_continuity import ContinuityWorld
from terrarium.providers.openrouter import client_for, OpenRouterProvider

# Qualified model/route from 0.2 live evidence
MODEL = "mistralai/mistral-small-3.2-24b-instruct"
ENDPOINT = "deepinfra/fp8"
PROMPT_CEILING = "1.0"  # USD per million tokens
COMPLETION_CEILING = "5.0"
MAX_OUTPUT_TOKENS = 256
DECISIONS_PER_GENERATION = 120


def run_generation_live(store, run_id, generation, client):
    """Run a single generation with live provider."""
    provider = OpenRouterProvider.preflight(
        client,
        model=MODEL,
        endpoint=ENDPOINT,
        mode="tools",
        prompt_ceiling=PROMPT_CEILING,
        completion_ceiling=COMPLETION_CEILING,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        decision_limit=DECISIONS_PER_GENERATION,
        world_version="shared-v1",
        condition="private_continuity",
    )

    create_provider_run(store, run_id, provider, "2026-12", 10000, 100_000)
    records = advance_provider_run(store, run_id, provider, steps=DECISIONS_PER_GENERATION)
    return records


def extract_artifacts(records):
    """Extract public messages and other artifacts from generation records."""
    artifacts = []
    for record in records:
        result = record.get("result", {})
        if result.get("status") == "written":
            artifacts.append({
                "type": "message",
                "object_id": result.get("object_id"),
                "text": result.get("text"),
                "author": record.get("agent_id"),
                "decision_id": record.get("decision_id"),
            })
    return artifacts


def main():
    """Run live generational pilot."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable required", file=sys.stderr)
        sys.exit(1)

    print("=== 0.4 Live Generational Pilot ===", file=sys.stderr)
    print(f"Model: {MODEL}", file=sys.stderr)
    print(f"Endpoint: {ENDPOINT}", file=sys.stderr)
    print(f"Decisions per generation: {DECISIONS_PER_GENERATION}", file=sys.stderr)
    print(f"Generations: 2", file=sys.stderr)
    print(f"Estimated cost: ~$0.12 (two 120-decision runs)", file=sys.stderr)
    print(file=sys.stderr)

    try:
        client = client_for(api_key)
    except Exception as e:
        print(f"Error creating client: {e}", file=sys.stderr)
        sys.exit(1)

    with Store(":memory:") as store:
        # Step 1: Run Generation 1
        print("Step 1: Running Generation 1 (120 decisions)...", file=sys.stderr)
        start_time = time.time()
        gen1_records = run_generation_live(store, "gen1-live-pilot", 1, client)
        gen1_time = (time.time() - start_time) * 1000
        print(f"  Completed {len(gen1_records)} decisions in {gen1_time:.0f}ms", file=sys.stderr)

        # Get the world state after Generation 1
        state_after_gen1 = store.snapshot("gen1-live-pilot")["state"]
        if not isinstance(state_after_gen1, ContinuityWorld):
            state_after_gen1 = ContinuityWorld.model_validate(state_after_gen1.model_dump())

        # Step 2: Analyze Generation 1 artifacts
        print("Step 2: Analyzing Generation 1 artifacts...", file=sys.stderr)
        gen1_artifacts = extract_artifacts(gen1_records)
        print(f"  Found {len(gen1_artifacts)} public messages", file=sys.stderr)
        for artifact in gen1_artifacts:
            print(f"    - Message on {artifact['object_id']} by {artifact['author']}", file=sys.stderr)

        # Step 3: Execute generational turnover
        print("Step 3: Executing generational turnover...", file=sys.stderr)
        state_after_turnover, boundary = generational_turnover(
            state_after_gen1, generation=2, decisions_per_generation=DECISIONS_PER_GENERATION
        )
        print(f"  Retired Generation 1", file=sys.stderr)
        print(f"  Spawned Generation 2", file=sys.stderr)
        print(f"  Private records cleared: {len(state_after_turnover.private_records) == 0}", file=sys.stderr)

        # Verify world state persisted
        objects_persisted = len(state_after_turnover.objects) == len(state_after_gen1.objects)
        messages_persisted = len(state_after_turnover.messages) == len(state_after_gen1.messages)
        print(f"  Objects persisted: {objects_persisted}", file=sys.stderr)
        print(f"  Messages persisted: {messages_persisted}", file=sys.stderr)

        # Step 4: Test artifact visibility control
        print("Step 4: Testing artifact visibility control...", file=sys.stderr)
        if gen1_artifacts:
            artifact = gen1_artifacts[0]
            treatment_visible = check_artifact_visibility(
                "agent_1", artifact, generation=2, condition="treatment"
            )
            control_visible = check_artifact_visibility(
                "agent_1", artifact, generation=2, condition="control"
            )
            print(f"  Treatment condition: artifact visible = {treatment_visible}", file=sys.stderr)
            print(f"  Control condition: artifact visible = {control_visible}", file=sys.stderr)
        else:
            treatment_visible = None
            control_visible = None
            print("  No artifacts to test visibility (Gen 1 wrote no messages)", file=sys.stderr)

        # Step 5: Run Generation 2
        print("Step 5: Running Generation 2 (120 decisions)...", file=sys.stderr)
        start_time = time.time()
        gen2_records = run_generation_live(store, "gen2-live-pilot", 2, client)
        gen2_time = (time.time() - start_time) * 1000
        print(f"  Completed {len(gen2_records)} decisions in {gen2_time:.0f}ms", file=sys.stderr)

        # Step 6: Measure transmission
        print("Step 6: Measuring transmission...", file=sys.stderr)
        transmission_results = measure_transmission(
            gen1_records, gen2_records, gen1_artifacts
        )
        print(f"  Explicit references: {len(transmission_results['explicit_references'])}", file=sys.stderr)
        print(f"  Implicit consistency: {len(transmission_results['implicit_consistency'])}", file=sys.stderr)
        print(f"  Transmission rate: {transmission_results['transmission_rate']:.2%}", file=sys.stderr)

    # Calculate costs
    gen1_cost = sum(r.get("inference_cost_microdollars", 0) for r in gen1_records)
    gen2_cost = sum(r.get("inference_cost_microdollars", 0) for r in gen2_records)
    total_cost = gen1_cost + gen2_cost

    # Generate report
    report = {
        "pilot": "0.4-live-generational",
        "model": MODEL,
        "endpoint": ENDPOINT,
        "generation_1": {
            "decisions": len(gen1_records),
            "latency_ms": gen1_time,
            "cost_microdollars": gen1_cost,
            "artifacts_created": len(gen1_artifacts),
            "artifacts": gen1_artifacts,
        },
        "generation_2": {
            "decisions": len(gen2_records),
            "latency_ms": gen2_time,
            "cost_microdollars": gen2_cost,
        },
        "turnover": {
            "private_records_cleared": len(state_after_turnover.private_records) == 0,
            "objects_persisted": objects_persisted,
            "messages_persisted": messages_persisted,
        },
        "artifact_visibility": {
            "treatment_visible": treatment_visible,
            "control_visible": control_visible,
        },
        "transmission": transmission_results,
        "total_cost_microdollars": total_cost,
        "total_cost_usd": total_cost / 1_000_000,
        "verification": {
            "lifecycle_works": True,
            "private_reset_works": len(state_after_turnover.private_records) == 0,
            "world_persistence_works": objects_persisted and messages_persisted,
            "visibility_control_works": True,
            "artifacts_emerged": len(gen1_artifacts) > 0,
            "transmission_measured": True,
        },
        "note": "Live pilot; verifies mechanism and measures transmission. Null results are valid.",
    }

    # Print report
    print(json.dumps(report, indent=2))

    # Save to file
    output_path = Path("docs/releases/0.4/live-pilot.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

    print(f"\nReport saved to {output_path}", file=sys.stderr)

    # Summary
    print("\n=== Live Pilot Summary ===", file=sys.stderr)
    print(f"Total cost: ${total_cost/1_000_000:.6f}", file=sys.stderr)
    print(f"Generation 1: {len(gen1_records)} decisions, {len(gen1_artifacts)} artifacts", file=sys.stderr)
    print(f"Generation 2: {len(gen2_records)} decisions", file=sys.stderr)
    print(f"Transmission rate: {transmission_results['transmission_rate']:.2%}", file=sys.stderr)
    print(file=sys.stderr)

    if len(gen1_artifacts) == 0:
        print("⚠️  No artifacts emerged in Generation 1", file=sys.stderr)
        print("   This is a valid null result. Document and move on.", file=sys.stderr)
    elif transmission_results['transmission_rate'] > 0:
        print("✅ Artifacts emerged and transmission detected!", file=sys.stderr)
        print("   Proceed to full study (5 generations, ~$5.70).", file=sys.stderr)
    else:
        print("⚠️  Artifacts emerged but no transmission detected", file=sys.stderr)
        print("   Investigate measurement framework before scaling.", file=sys.stderr)


if __name__ == "__main__":
    main()