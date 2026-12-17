# Checking a source independently

Work with the [empty form](reader-form.psv), [selection protocol](PLAN.md), [translation guide](../../../../.claude/skills/decision-translate/SKILL.md), [goal codes](../../DecisionPrinciples/Evidence.lean) and [principle signals](../../DecisionPrinciples/Standards.lean). The form covers all 123 development records in a deterministic order unrelated to their dispositions. It contains no coding, choice keys or predictions. The stories themselves can reveal the recorded choices. Keep the study results and other readings closed. Some accounts describe distressing events. Keep the source material local.

From the repository root, create a private working copy with a new file name. The first command refuses to overwrite an existing file. The second prints one numbered account. It never writes the source to the form. Save each completed row and repeat the second command to see the next blank entry.

```sh
study=lib/decision-principles/studies/narrative-review
form="$HOME/decisiondsl-reading.psv"
python3 "$study/independent.py" --blank "$form"
python3 "$study/independent.py" --next "$form" --corpus ../paper-copilot/data/decision-corpus
```

For a record with no eligible two-action comparison, fill every field after the key with a dash. Otherwise keep the two actions in source mention order. A comparison requires the same actor, event and decision window. Prefer the first completed comparison and otherwise take the first open comparison. A later question can refer to a different choice. Never add an unstated alternative. A source can explicitly report declining an offer or stopping an ongoing practice. Preserve uncertainty about access.

| Field | What to enter |
| --- | --- |
| first, second | First line naming each action in the comparison. Repeat the number if both are on the same line. |
| completed | Line reporting the decision, or a dash for an unresolved question. Omit the selected option. |
| accessOne, accessTwo | Lines establishing each action was available at that time. Use a dash for unknown. |
| evidence | Lines supporting pre-choice circumstances or a stated purpose. Keep later effects out. |
| purpose | Subset of evidence giving an explicit purpose at decision time. Use a dash for none. |
| cues, stated | Cue and End names. Only explicitly reported ends belong in stated. Use a dash for no code. |
| oneRoutes, twoRoutes | Route names. Use a question mark for unknown means, a dash for known empty. Apply the same criterion to both actions. |
| proposal, signals | Position 1 or 2 following a proposal or practice and corresponding Signal names. Use 0 and a dash without one. |

Use increasing, one-based line numbers. Separate multiple lines or codes with commas and no spaces. Preserve the header, row keys and order. Keep questions of interpretation in a separate private note. The following check requires all entries. It only validates the structure and code names.

```sh
python3 "$study/independent.py" --check "$form"
sha256sum "$form"
```

Keep that version and its checksum separate from later discussion. After the reading is saved, the coordinator can run `python3 "$study/independent.py" --compare "$form"` to list field differences. Agreement cannot establish source fidelity. Read the passages behind any disputed actor, timing, access, purpose or route. Two descriptions can share a line without representing the same event. A structural check cannot verify the independence of a reader. The completed reading and any adjudication belong in a separate study version.
