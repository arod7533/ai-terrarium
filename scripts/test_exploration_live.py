"""Test if exploration condition works with live provider.

Simple test to isolate the routing verification issue.
"""

import os
import sys

from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.providers.openrouter import client_for

MODEL = "mistralai/mistral-small-3.2-24b-instruct"
ENDPOINT = "deepinfra/fp8"

def main():
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY required", file=sys.stderr)
        sys.exit(1)

    print("Testing exploration condition with 4 decisions...", file=sys.stderr)
    
    try:
        client = client_for(api_key)
        from terrarium.providers.openrouter import OpenRouterProvider
        
        provider = OpenRouterProvider.preflight(
            client,
            model=MODEL,
            endpoint=ENDPOINT,
            mode="tools",
            prompt_ceiling="1.0",
            completion_ceiling="5.0",
            max_output_tokens=256,
            decision_limit=4,
            world_version="shared-v1",
            condition="exploration",
        )
        
        with Store(":memory:") as store:
            create_provider_run(store, "test-exploration", provider, "2026-12", 10000, 100_000)
            records = advance_provider_run(store, "test-exploration", provider)
            print(f"Success! Completed {len(records)} decisions", file=sys.stderr)
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()