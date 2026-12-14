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
