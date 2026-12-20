"""Fail closed when executable shared-world rules differ from a saved profile."""
from hashlib import sha256
from pathlib import Path


def rules_fingerprint():
    root = Path(__file__).parent
    digest = sha256()
    for name in ("shared_world.py", "conditions.py", "private_continuity.py", "domain.py", "delivery_diagnostic.py", "delivery_live.py"):
        digest.update(name.encode())
        digest.update((root / name).read_bytes())
    return digest.hexdigest()


def verify_rules(config):
    if config.get("rules_version") != "shared-v1" or config.get("synthetic"):
        return
    if config.get("rules_fingerprint") != rules_fingerprint():
        raise ValueError("Historical world rules are unqualified for resume; inspect recorded replay instead")
