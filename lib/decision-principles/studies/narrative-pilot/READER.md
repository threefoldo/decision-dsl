# Source check for another reader

Work with a **copy** of [reader-form.psv](reader-form.psv), one row per account. The selection is targeted. Use the original texts, the [selection protocol](PLAN.md), the [translation guide](../../../../.claude/skills/decision-translate/SKILL.md) and the [code lists](../../DecisionPrinciples/Evidence.lean). Leave the other study files closed until the form is saved. The author may reveal the answer. Keep both actions in the order the author mentions them.

From the repository root, print one numbered local account at a time. Replace the example key with the key in the form. Keep the source text local.

```sh
pilot=lib/decision-principles/studies/narrative-pilot
python3 "$pilot/inventory.py" ../paper-copilot/data/decision-corpus --read E06
```

- **first and second** give one source line per explicit action. Both may be on one line. If there is no eligible pair, use a dash in every field after the key.
- **completed** gives the line recording a completed decision. Use a dash for a pending comparison. Do not enter the selected option.
- **accessOne and accessTwo** give the lines establishing that each action could be taken in this decision window. A mention alone is insufficient. Use a dash for unknown access.
- **evidence** gives the lines supporting the circumstances or stated purposes at the decision. Exclude later effects. **purpose** is the subset where the writer explicitly reports a purpose at decision time. Use a dash if absent.
- **cues and stated** use the Cue and End names in the code lists. Enter only explicit purposes in stated. A dash denotes no applicable code.
- **oneRoutes and twoRoutes** give the Route names for plausible means under the same criteria. Use a question mark for unknown means. A dash denotes a known empty list.

Use one-based line numbers in increasing order, comma-separated, and the same comma convention for multiple codes. Keep the file free of prose. Preserve uncertain timing, actors and roles in a separate private note for adjudication. After saving the reading, the coordinator can run the comparison from the repository root.

```sh
python3 "$pilot/reader.py" /path/to/completed-copy.psv
```

The comparison shows fields requiring a closer look. A shared line reference can concern different facts. A different line may describe the same event. Neither agreement nor disagreement selects a correct reading or changes any result.
