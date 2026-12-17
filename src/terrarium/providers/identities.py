"""Reviewed native serving IDs; never infer an alias from a completion itself.

Source: OpenRouter's model endpoint catalog, checked 2026-12-16.
https://openrouter.ai/api/v1/models/mistralai/mistral-small-3.2-24b-instruct/endpoints
"""


REVIEWED_IDENTITIES = {
    ("mistralai/mistral-small-3.2-24b-instruct", "DeepInfra", "deepinfra/fp8"): (
        "DeepInfra | mistralai/mistral-small-3.2-24b-instruct-2506",
        "mistralai/mistral-small-3.2-24b-instruct-2506",
    ),
}


def routing_identities(model, endpoint, entry):
    reviewed = REVIEWED_IDENTITIES.get((model, entry["provider_name"], endpoint))
    if reviewed is None:
        return [model], "exact-canonical-id"
    catalog_name, native = reviewed
    if entry.get("name") != catalog_name:
        raise ValueError("Reviewed native model identity differs from the current endpoint catalog")
    return [model, native], catalog_name
