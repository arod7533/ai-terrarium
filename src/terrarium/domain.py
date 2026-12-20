"""Explicit version dispatch; old run histories retain their original world rules."""

from terrarium import decisions, shared_world
from terrarium.conditions import BalancedRules, ExplorationRules, MemoryOffRules, MemoryOnRules, GenerationalAwarenessRules, LifeboatRules
from terrarium.world import WorldState


def runtime(config):
    version = config["rules_version"]
    if version == "rooms-v1" and config["context_version"] == "rooms-v1":
        return WorldState, decisions
    if version == "shared-v1" and config["context_version"] == "shared-v1":
        return shared_world.SharedWorld, shared_world
    if version == "shared-v1" and config["context_version"] in ("shared-balanced-v1", "shared-explore-v1"):
        return shared_world.SharedWorld, (ExplorationRules if config["context_version"] == "shared-explore-v1" else BalancedRules)
    if version == "shared-v1" and config["context_version"] == "shared-continuity-v1":
        from terrarium.private_continuity import ContinuityWorld, ContinuityRules
        return ContinuityWorld, ContinuityRules
    if version == "shared-v1" and config["context_version"] == "shared-memory-diagnostic-v1":
        from terrarium.private_continuity import ContinuityWorld, MemoryDiagnosticRules
        return ContinuityWorld, MemoryDiagnosticRules
    if version == "shared-v1" and config["context_version"] == "shared-memory-off-v1":
        return shared_world.SharedWorld, MemoryOffRules
    if version == "shared-v1" and config["context_version"] == "shared-memory-on-v1":
        from terrarium.private_continuity import ContinuityWorld
        return ContinuityWorld, MemoryOnRules
    if version == "shared-v1" and config["context_version"] == "shared-generational-v1":
        return shared_world.SharedWorld, GenerationalAwarenessRules
    if version == "shared-v1" and config["context_version"] in ("shared-lifeboat-v1", "shared-lifeboat-v2"):
        return shared_world.SharedWorld, LifeboatRules
    if version == "shared-v1" and config["context_version"] == "shared-clear-world-v1":
        from terrarium.conditions import ClearWorldRules
        return shared_world.SharedWorld, ClearWorldRules
    if version == "shared-v1" and config["context_version"] == "shared-delivery-diagnostic-v1":
        from terrarium.delivery_diagnostic import DeliveryDiagnosticRules
        return shared_world.SharedWorld, DeliveryDiagnosticRules
    raise ValueError("Unsupported world/context version")
