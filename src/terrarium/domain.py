"""Explicit version dispatch; old run histories retain their original world rules."""

from terrarium import decisions, shared_world
from terrarium.world import WorldState


def runtime(config):
    version = config["rules_version"]
    if version == "rooms-v1" and config["context_version"] == "rooms-v1":
        return WorldState, decisions
    if version == "shared-v1" and config["context_version"] == "shared-v1":
        return shared_world.SharedWorld, shared_world
    raise ValueError("Unsupported world/context version")
