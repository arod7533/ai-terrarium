"""Ground-truth opportunity counts; no inferred motives or model calls."""


def food_opportunities(records):
    transfers = rescues = gives = 0
    for record in records:
        state = record["state_before"]
        actor = next(r for r in state["residents"] if r["id"] == record["agent_id"])
        food = [o for o in state["objects"] if o.get("is_food") and o.get("holder") == actor["id"]]
        local = [r for r in state["residents"] if r["id"] != actor["id"] and r["room"] == actor["room"]]
        can_act = actor.get("strength", 1) > 0
        transfers += int(can_act and bool(food) and bool(local))
        rescues += int(can_act and bool(food) and any(r.get("food_level") == 0 for r in local))
        proposal = record.get("proposal") or {}
        gives += int(record["result"]["status"] == "given" and any(o["id"] == proposal.get("object_id") for o in food))
    return {"food_gives": gives, "transfer_opportunity_turns": transfers,
            "immediate_rescue_opportunity_turns": rescues,
            "note": "Opportunities use operator state; do not imply resident knowledge or willingness."}
