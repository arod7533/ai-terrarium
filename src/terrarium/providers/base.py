"""Provider-neutral contract consumed by the durable decision loop."""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ProviderResult:
    proposal: object
    cost_microdollars: int | None
    usage: dict
    provider_request_id: str | None
    metadata: dict = field(default_factory=dict)


@dataclass(frozen=True)
class ReceivedResponse:
    """Allowlisted received evidence to persist before provider interpretation."""
    evidence: dict


class ProviderProfile(Protocol):
    def manifest(self) -> dict: ...
    def build_request(self, context: dict, decision: int) -> dict: ...
    def reservation(self, request: dict) -> int: ...


class ParsedProvider(ProviderProfile, Protocol):
    def __call__(self, request: dict) -> ProviderResult: ...


class ReceivingProvider(ProviderProfile, Protocol):
    def __call__(self, request: dict) -> ReceivedResponse: ...
    def normalize_response(self, evidence: dict) -> ProviderResult: ...


Provider = ParsedProvider | ReceivingProvider
