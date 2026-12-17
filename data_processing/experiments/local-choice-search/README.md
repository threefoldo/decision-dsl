# Local search for decisions with real alternatives

The strongest personal accounts give the options and a reason in the same retrospective report. A separate dialogue corpus records what someone said before an amount was entered. Those statements provide earlier evidence, but they do not by themselves explain the final amount.

## Search and review

I screened 144,183 indexed records across HappyDB, Scruples, Stack Exchange, Reddit SHP and Amazon reviews. I used the original poster’s text for SHP. I excluded known HappyDB writers from the original review, extra gap cases, six earlier examples and the interaction study. For the other sources I checked selected source IDs against the project studies. Anonymous records cannot establish distinct identities across datasets. The index also includes 1,017 donation conversations, screened separately, 1,030 already studied CaSiNo negotiations and 4,143 Druglib records. I left the latter two groups out of this search.

The exploratory text search used phrases about choices, invitations, communication channels and possible reasons. The final filters in scan.py reproduce a pool of 7,551 narrative hits. I refined the search after seeing examples. The 15 entries in [accounts.psv](accounts.psv) are a deliberately selected review list, with source locators and evidence limitations. They cannot estimate how often the criteria hold. I checked the original HappyDB CSV and Scruples archive against the indexed text for all 15, normalizing line endings for HappyDB. No model-generated explanation, inferred reason or missing option was supplied as evidence.

### Four accounts with explicit alternatives and a reported reason

| Source and decision point | Choice | Reason in the account | What remains open |
|---|---|---|---|
| HappyDB 122244, initial holiday offer | Stay alone instead of traveling with parents | Wanted the house to themselves | Remote contact is unknown. The later family plans belong to another decision. |
| Scruples audzqv, after a conflict | Sit in a separate room instead of joining the group | Avoid socializing with a person who had mistreated them | Leaving the property depended on a ride and was unavailable. |
| Scruples ac0vgn, at the carnival | Leave one food line for a shorter one with similar food | Reduce the wait for friends | A later disagreement about sending a text is a different choice. |
| Scruples aecete, a week before an event | Postpone a difficult conversation instead of phoning immediately | Honor plans already made | This is the initial decision to wait. The actual conversation happened earlier than planned when the partner asked directly. |

None isolates a general preference for speaking in person versus remotely. Two useful boundaries are aaotqd, where a text served to locate a phone without waking a baby, and axm5jc, where two people already together used messages to avoid speaking across a passenger. In the latter, the channel and shared location are separate facts. In awq9p0 the writer declined an offered arrangement to keep family members together. The other household’s availability remains unverified.

### Earlier evidence and a separate decision field

I searched one copy of the 1,017 PersuasionForGood dialogues for a recipient cue before an explicit zero-to-two-dollar range from the other speaker. Nine dialogues matched, from nine different recipient IDs. I inspected all nine and recorded them in [dialogues.psv](dialogues.psv). Five expressed a choice or willingness early. One expressed conditional willingness. The remaining three are candidates for a run with the conversation cut off before the first stated choice.

| Dialogue | Inclusive last usable turn ID | Evidence available then | Recorded donation |
|---|---|---|---|
| 497 | 515 | Transparency concerns and a past reason for supporting another institution | $0.25 |
| 2244 | 2259 | Questions about overhead and a stated shortage of money | $0.01 |
| 15413 | 15428 | A preference for over 90 percent reaching beneficiaries | $1.00 |

The cutoff is a global utterance ID in the archive. Use only the matching conversation through that turn. Keep the later dialogue, participant profile, intended amount and donation fields outside the inputs. Score separately against donation_ee in conversations.json. In 18915 the recipient discussed giving a quarter and the recorded amount was zero. This case stays separate. No recipient’s exact motive is independently verified. The cutoffs were reviewed retrospectively with no second reader. Use these for development and reserve unseen cases for a blind test.

## Lean check on the family-trip case

[122244.json](122244.json) follows the source’s option order. Both actions were offered. Option 1 includes the parents in person. Option 2 means staying home alone. The report gives no way to determine whether someone would call or send messages. The channel for 2 remains unknown. In 1.7 this also admits an in-person completion that the adults’ trip would rule out. The input format cannot yet specify a subset of channels. The explicit wish for sole use of the house stays in the evidence table because there is no exact matching goal in the current vocabulary. The holiday is a situational cue only.

The existing Lean driver returns both options as feasible and both as possible under all seven priorities. No priority singles out staying home. Under a hypothetical no-contact assumption for option 2, the distance rule favors the trip because it first requires contact. With a hypothetical phone call or message, the same rule favors staying home. Changing the observed answer leaves these forward results unchanged. Neither assumption is reported. The next distinction worth testing is **wanting time alone versus wanting contact at a distance**. Compare 122244 with audzqv to avoid equating privacy with avoidance of a particular person.

## Reproduce locally

From the repository root with Python 3.10+, the existing Lean toolchain and the local corpus, run

```sh
folder=data_processing/experiments/local-choice-search
python3 "$folder/scan.py" ../paper-copilot/data/decision-corpus
python3 pages/case_runs.py --observed 2 < "$folder/122244.json"
```

The scan verifies four source hashes, the shortlisted source records, the nine transcript matches and their separate recorded donations. Use --hits for the full narrative candidate IDs. In Scruples the original_id column refers to post_id, in HappyDB to hmid. For the sensitivity checks set the second plan’s channel to apart, message or liveRemote on a copy, leaving every other input fixed. Repeat with --observed 1. No source files, published experiments or Lean rules are changed by the search.
