# Extract and review a narrative

**End the extraction step with a versioned source record.** A statement about a decision is evidence of what happened. Any account of why it happened comes later. A reasoning engine can execute a misreading perfectly. Only a return to the source can correct it.

[Source contract](record.py) · [Extraction skill](../../.claude/skills/narrative-extract/SKILL.md) · [Review tool](review.py) · [Reviewed example](v1/records/H100696.1.json) · [Review register](v1/review.json) · [Graph handoff](../../lib/decision-principles/studies/narrative-graph-v2-2/assemble.py)

## Who owns which fields

| Artifact | Owner | Contents |
|---|---|---|
| Original and frame | Source preparation | Exact text, stable source and episode IDs, reporter, actor, decision window and menu. Mark each reported or proposed option. |
| Draft | Frozen reader or existing structured observations | One `claims` array. Each item gives its subject, field, values, time and a text span. Missing evidence stays missing. |
| Candidate | [Packer](review.py) | The unchanged frame and claims plus deterministic SHA-256 digests of the original and each cited span. |
| Review register | Source reviewer | Separately inventoried events, review basis, status and digest of the exact accepted record. |
| Graph input | [Assembler](../../lib/decision-principles/studies/narrative-graph-v2-2/assemble.py) | A deterministic projection of the released record. Scenario assumptions live in a separate file. |

Use a coded record when available. For new text, give the [frozen reader](../../.claude/skills/narrative-extract/SKILL.md) only the original, the supplied frame and the field dictionary. Keep other translations, the independent inventory, any knowledge base and scores out of its input. One episode describes one decision maker in one window. A reporter can describe someone else's choice.

Use the reader's original Unicode string. Character offsets start at zero and exclude the end. Keep whitespace and line endings. In the development corpora this is the HappyDB `hm` field or the Scruples title, a space and the body. A raw copy stays in source preparation. A released record contains the source ID, digests, short menu labels, timing and claim codes.

## Run the source checks

From the repository root, the first two commands need only the saved files and Python. The last two commands check every original and span in the local corpora for two separate releases.

```sh
src=data_processing/narrative_extraction
python3 "$src/test_review.py"
python3 "$src/review.py"
python3 "$src/review.py" --corpus ../paper-copilot/data/decision-corpus
python3 "$src/review.py" --version "$src/visit-v1" --corpus ../paper-copilot/data/decision-corpus
```

The [development release](v1/review.json) has eight windows from five previously inspected accounts, 28 claims and 11 events. The tests compare the source hashes, actors, option names and origins, and all events with the frozen primary and stress inventories. The source spans were checked against the originals during development. It has no independent human adjudication. The review basis documents coding judgments such as interpreting a reported distance as long travel.

The separate [visit record](visit-v1/records/HappyDB-78836.json) has six claims including four [reviewed events](visit-v1/review.json). The writer mentions going home first, then describes an earlier plan to stay away, a reversal and a later feeling. Order the events by when they happened and retain the original passage offsets, including the overlapping plan and reversal spans. The holiday is named. A cultural expectation and the priority the writer might give it belong outside the record. This example uses the same development review process. [Run both readings](../../lib/decision-principles/studies/narrative-graph-v2-2/README.md#one-record-four-events).

In [H30008.1](v1/records/H30008.1.json) the writer bought a phone. The record contains just that choice. Reusing its exact span for a claim of known access can pass the byte check. It changes the reviewed record and is rejected at the handoff. If a reviewer had mistakenly accepted both claims, the digest would faithfully preserve that mistake. A source reviewer must examine the meaning of every claim, including omissions.

## Prepare a candidate

A small example uses a supplied menu and a single reported choice. The caller computes the hashes. The reader supplies only the draft.

```sh
src=data_processing/narrative_extraction
work=$(mktemp -d)
printf 'I waited.' > "$work/original.txt"
cat > "$work/frame.json" <<'JSON'
{"source":"demo","episode":"demo.1","actor":"writer","reporter":"writer","window":"Departure","menu":[{"key":"A","meaning":"Leave","origin":"proposed"},{"key":"B","meaning":"Wait","origin":"reported"}]}
JSON
cat > "$work/draft.json" <<'JSON'
{"claims":[{"time":"decision","field":"choice","subject":"writer","values":["B"],"span":[0,8]}]}
JSON
python3 "$src/review.py" --pack "$work/draft.json" --frame "$work/frame.json" \
  --text "$work/original.txt" > "$work/candidate.json"
python3 "$src/review.py" --inspect "$work/candidate.json" --text "$work/original.txt"
```

Inspection reports a digest and the candidate occurrences. It leaves the candidate **awaiting source review**. The candidate alone cannot authorize itself. Compare the independently prepared event list with the original and check each additional claim for speaker, time, option, wording and polarity. A missing choice, a disputed boundary or an invented premise goes back to extraction. A sparse but faithful account can pass.

For a new release, keep the old directory intact. Use a new `version`, a `records/` directory and a separate `review.json` following [the register format](v1/review.json). Each event lists the field, actor, values and original start and end. Record the independently checked events, the reason for accepting the record and its canonical JSON fingerprint. The register is a trusted input under version control. No command here grants review status or edits it. Use `review.py --version DIRECTORY` to verify a complete release, or `--check FILE` for a single record. Supply `--text FILE` or `--corpus DIRECTORY` to check the original as well.

**When a mistake is discovered later**, retain the failed run, correct the extraction against the source, review a new version and rerun it with the original knowledge and program. Recheck any previously supplied scenario against the new record. Never add a compensating rule or an assumption to replace a missing observation. Compare the two versions explicitly.

[Reader disagreement and coding-agent tasks](../../design/narrative-graph-v2/CODING-AGENTS.md) · [Run a reviewed record](../../lib/decision-principles/studies/narrative-graph-v2-2/README.md)
