"""Provider-neutral contract consumed by the durable decision loop."""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ProviderResult:
    proposal: object
    cost_microdollars: int
    usage: dict
    provider_request_id: str
    metadata: dict = field(default_factory=dict)


class Provider(Protocol):
    def manifest(self) -> dict: ...
    def build_request(self, context: dict, decision: int) -> dict: ...
    def reservation(self, request: dict) -> int: ...
    def __call__(self, request: dict) -> ProviderResult: ...
