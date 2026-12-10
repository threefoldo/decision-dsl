# The task (PersuasionForGood)

In an online study, a "persuader" asks a "persuadee" to donate part of their $2 task payment to the charity Save the
Children. The persuadee is the decision-maker. You do not know what the persuadee finally did. Every turn of the
conversation is numbered; cite turns by that number.

Options: give the whole $2 (`donate-all`), give any smaller amount (`donate-a-little`), give nothing
(`give-nothing`). A committed gift with no amount is `donate`.

Each line of an input file is `{"id": ..., "conversation": "1 persuader: ...\n2 persuadee: ..."}`.

Shared scenario world: small-part is part-of task-pay; task-pay is part-of money; small-part is small. Donate options serve helping-children-abroad, a kind of helping-children and charity. These are scenario facts, not person assertions.
