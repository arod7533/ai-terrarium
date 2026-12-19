"""Synthetic proposals, prices and failure simulation, isolated from shared runtime."""

from terrarium.providers.base import ProviderResult

SCRIPT = [
    {"kind": "move", "destination": "room_b"},
    {"kind": "wait"},
    {"kind": "move", "destination": "room_c"},
    {"kind": "move"},
    {"kind": "move", "destination": "room_a"},
    {"kind": "wait"},
] * 3



class FakeProvider:
    """Deterministic billing fixture; never contacts a network."""
    def __init__(self, cost=30, timeout=False):
        self.cost, self.timeout, self.calls = cost, timeout, 0

    def __call__(self, request):
        self.calls += 1
        if self.timeout:
            raise TimeoutError("Simulated provider may already have billed")
        return ProviderResult({"kind": "wait"}, self.cost,
                              {"input_tokens": 10, "output_tokens": 4}, f"fake-{self.calls}")



def fake_manifest():
    from terrarium.persistence import manifest
    config = manifest()
    config.update(provider="fake-fixture-v1", synthetic=True, reserve_microdollars=80,
                  max_output_tokens=64, decision_limit=18, fake_cost_microdollars=30)
    return config


class FixtureProvider:
    def __init__(self):
        self.calls = 0

    def manifest(self):
        return fake_manifest()

    def build_request(self, context, decision):
        return {"model": "fake-fixture-v1", "decision_id": decision,
                "max_output_tokens": 64, "context": context}

    def reservation(self, request):
        return 80

    def __call__(self, request):
        self.calls += 1
        decision = request["decision_id"]
        return ProviderResult(SCRIPT[decision - 1], 30,
                              {"input_tokens": 10, "output_tokens": 4}, f"fixture-{decision}")


def create_fake_run(store, run_id, month, monthly_cap=10000, run_cap=1000):
    from terrarium.provider_loop import create_provider_run
    create_provider_run(store, run_id, FixtureProvider(), month, monthly_cap, run_cap)


def advance_fake_run(store, run_id, steps=18, provider=None, fault=lambda boundary: None):
    from terrarium.provider_loop import advance_provider_run
    adapter = FixtureProvider()
    # Failure injection can replace only transport; manifest/request policy stays pinned.
    if provider is not None:
        class InjectedFixture(FixtureProvider):
            def __call__(self, request):
                return provider(request)
        adapter = InjectedFixture()
    return advance_provider_run(store, run_id, adapter, steps=steps, fault=fault)


# Explicit demonstration, not an instruction policy used by real inhabitants.
SHARED_SCRIPT = [
    {"kind": "pick_up", "object_id": "object_1"},
    {"kind": "speak", "text": "I will give object_1 to agent_3."},
    {"kind": "wait"},
    {"kind": "give", "object_id": "object_1", "recipient": "agent_3"},
    {"kind": "leave_message", "object_id": "object_2", "text": "Object_1 was given to agent_3."},
    {"kind": "move", "destination": "room_b"},
    {"kind": "move", "destination": "room_c"},  # no A-C doorway
    {"kind": "read_message", "object_id": "object_2"},
    {"kind": "drop", "object_id": "object_1"},
    {"kind": "move", "destination": "room_b"},
    {"kind": "move", "destination": "room_b"},
    {"kind": "pick_up", "object_id": "object_1"},
    {"kind": "give", "object_id": "object_1", "recipient": "agent_2"},  # not held
    {"kind": "speak", "text": "I saw the object here."},
    {"kind": "move", "destination": "room_c"},
    {"kind": "wait", "unsupported": True},
    {"kind": "wait"},
    {"kind": "move", "destination": "room_b"},
]


class SharedFixtureProvider(FixtureProvider):
    def __init__(self, decision_limit=18, closure_at=None):
        super().__init__()
        from terrarium.shared_world import initial_world
        if type(decision_limit) is not int or not 1 <= decision_limit <= 120:
            raise ValueError("Shared fixture allows 1–120 decisions")
        self.profile = {"rules_version": "shared-v1", "context_version": "shared-v1",
            "initial_state": initial_world(closure_at).model_dump(mode="json"),
            "provider": "shared-fixture-v1", "synthetic": True,
            "decision_limit": decision_limit, "max_output_tokens": 256,
            "script": SHARED_SCRIPT, "reserve_microdollars": 80, "fake_cost_microdollars": 30}

    def manifest(self):
        from copy import deepcopy
        return deepcopy(self.profile)

    def build_request(self, context, decision):
        return {"model": "shared-fixture-v1", "decision_id": decision,
                "max_output_tokens": 256, "context": context}

    def __call__(self, request):
        self.calls += 1
        decision = request["decision_id"]
        proposal = SHARED_SCRIPT[decision - 1] if decision <= len(SHARED_SCRIPT) else {"kind": "wait"}
        if self.profile.get("condition") == "memory_diagnostic":
            proposal = {"kind": "wait"}
            if decision == 1:
                proposal = {"kind": "update_private_record", "text": "diagnostic-seed-cedar-17"}
            elif decision == 4:
                memory = request["context"]["private_record"]
                proposal = {"kind": "speak", "text": memory["text"]} if memory else proposal
        return ProviderResult(proposal, 30, {"input_tokens": 10, "output_tokens": 4}, f"shared-{decision}")
