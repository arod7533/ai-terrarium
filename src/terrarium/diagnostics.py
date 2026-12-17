"""Read-only interpretation of saved evidence; never repairs proposals or sends calls."""

import json
from collections import Counter


def decision_diagnostic(record, max_output_tokens=None):
    metadata = record.get("provider_metadata")
    metadata = metadata if isinstance(metadata, dict) else {}
    output = metadata.get("output")
    output = output if isinstance(output, dict) else {}
    findings = []
    raw_calls = output.get("tool_calls")
    calls = raw_calls if isinstance(raw_calls, list) else []
    if record["result"]["status"] == "invalid_output":
        if raw_calls is not None and not isinstance(raw_calls, list):
            findings.append("malformed_tool_envelope")
        if output.get("refusal"):
            findings.append("provider_refusal")
        if metadata.get("finish_reason") == "length":
            findings.append("provider_reported_length_limit")
        if len(calls) > 1:
            findings.append("multiple_tool_calls")
        for call in calls:
            if not isinstance(call, dict) or not isinstance(call.get("function"), dict):
                findings.append("malformed_tool_envelope")
                continue
            function = call["function"]
            try:
                args = json.loads(function.get("arguments") or "")
            except (ValueError, TypeError):
                findings.append("malformed_tool_arguments_json")
            else:
                if function.get("name") == "wait" and args != {}:
                    findings.append("wait_requires_empty_arguments")
                if isinstance(args, dict) and {"observation", "previous_result", "recent_events"} & args.keys():
                    findings.append("context_in_tool_arguments")
        if not calls and metadata:
            findings.append("text_without_parsed_action" if output.get("content") else "missing_action_output")
    usage = record.get("usage")
    usage = usage if isinstance(usage, dict) else {}
    if (type(max_output_tokens) is int and type(usage.get("completion_tokens")) is int
            and usage["completion_tokens"] >= max_output_tokens):
        findings.append("reported_output_at_limit")
    return {"decision_id": record["decision_id"], "agent_id": record["agent_id"],
            "status": record["result"]["status"], "findings": findings,
            "finish_reason": metadata.get("finish_reason"),
            "completion_tokens": usage.get("completion_tokens")}


def diagnose(records, max_output_tokens=None):
    decisions = [decision_diagnostic(r, max_output_tokens) for r in records]
    return {"findings": dict(Counter(f for d in decisions for f in d["findings"])),
            "decisions": decisions,
            "note": "Evidence flags, not a proven causal diagnosis. Reaching a token limit alone does not prove truncation."}
