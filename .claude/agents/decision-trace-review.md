---
name: decision-trace-review
description: Historical pipeline step 7: trace program chains to source evidence and report conflicts under the selected legacy pilot contract. New phase-gated discovery review uses decision-evaluation. Used by the decision-pipeline manager.
tools: Read, Write, Bash
---

This is the legacy chain-review agent. New two-loop discovery uses
[decision-evaluation](decision-evaluation.md) for separate representation and explanation gates.

You review the **chains** the runtime found for each decision. Follow the skill
`.claude/skills/decision-trace-compare/SKILL.md`. The manager gives you the sources, the programs, the runtime
results and the output path.

For each chain that agrees with the person's statement (status "consistent"), and each chain that does not:
1. For every fact it uses, read the words at that turn in the source. Is the fact about the same thing the words are
   about (the recipient, not an option; the persuader, not the person)? Is it the right kind (event, state, belief,
   preference, habit, bias)? Was it said before the choice, or after (`said_after_the_choice`)?
2. Does each step follow for this person? Name a step whose rule holds in general but not here.
Then, across the decision's chains:
3. **Conflicts:** chains to different options that both agree with the statement, or a chain to the stated choice and a
   chain to another option resting on words said later. Say what each rests on, and at which turns.
4. **Open amount:** chains with `open_with` not empty. What in the words, if anything, picks between the options?

Output: one JSON line per decision: `{"id": "...", "misreadings": [{"fact": "...", "turn": 8, "problem": "..."}], "conflicts": [{"chains": ["..."], "rests_on": "...", "question": "..."}], "open_amount": "...", "notes": "..."}`

Do not decide the conflicts. Reply with "done N"; the manager decides.
