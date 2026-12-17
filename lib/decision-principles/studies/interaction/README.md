# Interaction study · DecisionPrinciples 1.7

Can the same rules explain choosing a visit, a call or a message? The recorded choice is visible to the coder. Lean computes conditional comparisons without it. An independent reader has yet to check the coding. No preference rule has been established from these accounts.

## Replay

From the library root with the pinned Lean toolchain and Python 3.10 or newer, run

```sh
lake build
lake env lean studies/interaction/Checks.lean
python3 studies/interaction/replay.py
```

The script checks the file hashes, renders all 122 cases with pages/CaseTrace.lean, checks every pre-existing output field of the 100 original cases and compares the 29 interaction traces and all totals. The standalone release includes the driver and adapter under pages/. No model or network is required after installing the toolchain.

The baseline is the output of python3 pages/case_runs.py at 2ad2a52 using the 1.6 library. baseline.json maps source IDs to SHA-256 digests of each JSON object serialized by Python with sorted keys, default ASCII escaping and compact separators. We exclude only the two new interaction fields from the 1.7 comparison. The separate “before” column reuses predict with connection on the full menu for every case, even where there is no supporting clue. For new accounts it is an application of the old rule to new data.

## Accounts and coding

We froze PLAN.md, the selector, rules and controls in locks.sha256 before reading fresh accounts. Source is HappyDB original_hm.csv, megagonlabs/HappyDB revision b9e529e1e639db96871b6fa3250bf8664ba1ff85. Add --csv /path/to/original_hm.csv to replay.py to verify its SHA-256 and reselect the same IDs. select_cases.py uses the first five matches per query in file order, starting at hmid 90000, with 50–330 characters and previously unused writers. It excludes the earlier study writers listed in the script. The groups are searches, not behavior labels. One remote work account describes a morning goodbye. No weak match was replaced.

The 100 original question records stay separate. The seven menus from gaps-100/interaction.psv retain their channel codes. The remaining 93 have no interaction inputs. The two previously inspected controls (45651, 110046) are separate from the 20 fresh accounts. The latter include 19 analyst-proposed comparisons and one reference to commuting (121398). Mentioning the commute does not confirm access. The option labels and the later reactions in new.psv never enter Lean. A is the recorded action. B and optional C are comparisons. Runs 1–3 use the older feasible-menu convention.

For new.psv use the source ID, group, question, situation, decision, later reaction, two option labels, whether B is named, and codes for cues, stated ends, routes, signal, basis and pressure. A dash is an empty list or absent signal. A question mark marks missing information. The frozen model’s role is restricted to translation. The checked-in coding was prepared in this session with decision-translate, with no separate batch API, second reader or training run.

Each row of plans.psv fixes one counterpart and time window for comparison. These two labels scope the coding and stay outside the calculator. The task is onSite, live or unknown. Each plan gives channel (T in person, R live remote, M asynchronous message, A apart), availability, total actor travel minutes and extra effort beyond travel. Use y, n or ? for truth values. A zero and an unknown duration have different meanings. Assumptions and the outstanding question are reviewer notes. No source supplied a binding distance or minute limit. Only the synthetic checks exercise these caps. A reported impossible meeting is coded unavailable. Completing an action demonstrates that it was possible in that instance. This is retrospective information. We mark future plans as unknown when completion is unreported. Assumed extra effort such as preparing to leave home is a test input. It has no independent evidentiary weight.

During source review we removed the social occasion cue from 94621. Mother’s Day was a topic of conversation. Its role before the call was unknown. We also clarified which effort assumptions concern preparation and removed an unsupported extra effort flag for the Easter drive. Travel time alone rules out low effort there. These coding checks preceded the final replay and left the frozen comparison rules unchanged.

## Reasoning

1. Check evidence for connection. A compatible clue can link contact to a possible wish to sustain a bond. It cannot establish a channel preference.
2. Enumerate completions of missing facts. Each plan has one coherent channel per completion. Everyone is compared against the same task. Remove plans that cannot be taken. Contact, a shared place, joint participation and low effort are separate opportunities. A live conversation works remotely. An on-site task requires presence. Light means zero travel and no extra effort.
3. Keep all best options under each priority in Interaction.criteria. A later criterion breaks a tie. Possible survivors are the union across completions. Guaranteed survivors are the intersection, including ties. Multiple possibilities can represent a tie or uncertainty. A unique result counts as a contrast only when at least two options are feasible in every completion.
4. Compare the result with A separately. Repeat with unknown availability set to yes. Known barriers stay binding. The 14 comparisons for a menu are related sensitivity tests. They are never 14 independent observations.

## Results

Every original output matched. Of seven original menus, adding presence after contact narrows three (78836, 71958, 74323). Only 78836 always has two feasible options. In 78633 even a future gathering is uncertain. An equally shared birthday dinner and show (72276) stay tied on presence. Control 110046 excludes meeting in person on a weeknight. Even a strong preference for presence leaves video as the sole feasible action.

In 78836 driving twelve hours was possible and staying away was the earlier plan. Video was a proposed alternative. Connection in 1.6 keeps the drive and video. Contact in 1.7 keeps both as possible. A preference for being together leaves the drive. Low effort first leaves staying away or video. Granting access to video narrows that last result to video. Nothing in the account establishes the priority or what changed the writer’s mind.

Among the 20 fresh cases, connection was coded stated in four, contextual in one and unknown in 15. The old rule retained multiple options in 18. The new contact comparison retained multiple options in 16. Assuming access changes the possible set for at least one priority in eight cases. Without that assumption all 20 could be forced. Zero supports a robust preference contrast.

If both options are available and sharing a place matters after contact, ten retain only A, two retain only B (94621, 96529) and eight keep both. These counts combine task assumptions and retrospective coding. They are not predictive accuracy. The same pair of live channels in 96383 leaves video and phone tied. New information about visual contact could matter. In 92235 two places allow the same group to watch a game. A venue preference remains untested.

## Next evidence

Obtain accounts with two explicitly available routes and a pre-choice reason, then arrange independent coding without showing the proposed conclusion. Check a preference for distance in both directions. Separate who travels from who benefits, especially in 72988. Compare a live exchange with seeing faces, and compare sharing a venue with sharing an activity. Keep both offerings symmetric when testing a new difference. Keep behavioral claims provisional until those checks succeed.

See counts.json for totals, traces.jsonl for every comparison, and Checks.lean for controls including reversed order, missing modes, blocked plans and budget boundaries. The repository page tests change the answer separately and reorder the options across all coded menus.
