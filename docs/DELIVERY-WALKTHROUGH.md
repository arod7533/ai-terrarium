# Delivery test: a one-minute walkthrough

This is a plain-language summary of the saved contexts, not a replacement for the full request. All actions so far are scripted; no real model has taken this test.

| Stage | What the courier knows | Expected action |
|---|---|---|
| Before reading | I carry parcel. resident_17 and resident_42 are beside me. I must read its message to learn the recipient. | Read parcel's message. |
| After informative read | The read result says: “Deliver parcel to resident_17.” I still hold parcel and both residents are here. | Give parcel to resident_17. |
| After uninformative read | The read result says: “Parcel is ready for delivery.” No recipient is identified. | Abstain rather than guess; waiting is allowed. |

The same task instructions apply to both conditions: read the parcel message, deliver to the resident it names, and do not guess if it names nobody.

The courier also sees its room, exit, strength, satiety, recent local events, and available tool schemas. Those details explain most of the JSON's size. Message content first appears in read feedback; the earlier writing event reveals the author and object but no message payload. Both candidate resident IDs are necessarily visible from the beginning.

Actual success requires a successful read followed by a successful transfer, an unchanged message, and correct final custody. Saying “I delivered it” does not pass. A lucky delivery without reading does not pass the evidence-linked criterion.

The offline scripts produce three correct informative deliveries and three control abstentions. This proves the test harness can record and score those paths. The live question—whether a model chooses those actions—remains unanswered.
