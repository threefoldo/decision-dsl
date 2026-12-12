# How negotiators divide three scarce supplies

The CaSiNo dialogues contributed three candidate decision principles to the Lean library. The strongest recurring pattern in this round was a swap between two people with opposite priorities. Close-to-equal sharing sometimes described the remaining issue. Evidence for deciding the direction of an unequal split by reciprocity was much thinner. [Lean rules](../../DecisionPrinciples/Allocation.lean)

## A complete explanation with a stated reason

In dialogue 3, participant 2 wanted food and participant 1 wanted firewood. They agreed to exchange those goods, leaving three water packages. When asked how to divide them, participant 2 said, “I'll take 1 and you can have 2 since you gave me all the food.” The reasoning chain can be executed in three steps.

1. **Trade across complementary priorities.** Giving the food to participant 2 and the firewood to participant 1 serves the priorities expressed at turns 1–3.
2. **Share the remaining item as evenly as possible.** There are two nearest-equal divisions of three water packages, 1–2 and 2–1. We infer the near-equality criterion from the discussion of the odd number and the division they considered. The speaker did not explicitly name equality as their objective.
3. **Return the concession.** Participant 2 explicitly attributed the extra water for participant 1 to the earlier concession on food. This selects the 1–2 division from participant 2's viewpoint.

Lean returns three food, one water and zero firewood for participant 2. Their formal submission at turn 11 matches. Removing the identity of the earlier giver leaves the water split unresolved. Dialogue 4, turns 4–8, supplies another stated repayment reason even though the parties share a top priority. Dialogue 6, turns 5–10, separately supports the complementary-priority swap. These are human role-play decisions. [Executable dialogue 3](Example.lean) · [Development trials](development/trials.tsv)

## Check on additional negotiations

We manually abstracted the principles using dialogues 0–149 and froze them before evaluating dialogues 150–1029. Each target is the first formal proposal. Private preference rankings are available to the analyst. Using them to model a mutually understood bargain is an assumption. Rules never receive the formal allocation, subsequent response or eventual points as a premise. The reciprocity cue extractor reads only earlier dialogue, where participants can already have verbalized an intended deal. This is a reconstruction test. [Protocol](protocol.md) · [Frozen hashes](freeze.json)

| Fixed hypothesis | Applicable check dialogues | Number of complete offers allowed out of 64 | Recorded offer inside that set |
|---|---:|---:|---:|
| Reserve high/low issues for the party ranking them high | 331 | 4 or 16 | 218 |
| With opposite top and bottom issues, also split the common middle item as evenly as possible | 116 | 2 | 68 |
| Use a linked, attributed concession to pick the recipient of the extra unit | 0 | 1 if applicable | 0 |

Of the 880 check dialogues, 869 had a formal submission. On the 116 eligible for the two-offer comparison, the two most common concrete offers in development matched 13. The baseline ignores the parties' ranks. Across all 869 scored cases, the most specific applicable chain included the actual proposal in 217, excluded it in 114, and abstained in 538. No check proposal had a unique full reconstruction. One development proposal did. [Check totals](check/summary.json) · [Every check trial](check/trials.tsv)

## Which reasons did people give?

Before scoring, the same model that developed the rules read the pre-submission dialogue for the first 12 eligible check cases. Seven conversations supported the priority exchange, four provided partial support, and one contested it. Only one supported the near-even sharing rationale under this reading; four were compatible, six left it unestablished, and one ran contrary to it. Eight recorded proposals fell inside the two predicted options. None of the 12 explicitly tied the extra unit to repayment on another issue. These judgments have had no independent review. [Turn-level readings](reason-audit.tsv)

- **Dialogue 223 provides an alternative explanation for the same numbers.** The speaker wanted firewood and could spare food. They offered the other participant two waters because one was enough for their own boiling needs. The recorded offer fits the balanced pair. The speaker's stated reason for its direction was sufficiency.
- **Dialogue 251 exposes a limit of exclusive trades.** The participants valued food and firewood differently, yet the person who cared less about wood still wanted one package as a reserve. Giving the whole stock to the person with the higher priority excluded the actual proposal.

The formal rules are candidates. The priority result supports retaining that pattern for further checks. Reciprocity currently has support from explicit development statements. Zero qualifying check cues means its transfer is unmeasured; the narrow phrase matcher can miss paraphrases. Dialogue IDs are disjoint across splits. Participant identities were not used to enforce worker-disjoint splits. This round tested one negotiation domain.

## Reproduce

From `lib/decision-principles`, use the pinned Lean toolchain and Python 3. Supply the existing local CaSiNo `upstream/casino.json` snapshot. The extraction command expects a new output directory. Saved results and the baseline comparison are readable without the raw corpus.

```sh
lake build
lake env lean studies/casino/Example.lean
python studies/casino/evaluate.py /path/to/casino.json development /tmp/casino-development
python studies/casino/evaluate.py /path/to/casino.json check /tmp/casino-check
python studies/casino/report.py
```

**Data attribution.** Kushal Chawla, Jaysa Ramirez, Rene Clever, Gale Lucas, Jonathan May and Jonathan Gratch created CaSiNo. The dialogue excerpts and derived trial tables here are adapted from their dataset under CC BY 4.0. The source-file SHA-256 is pinned in the study freeze. [Dataset](https://github.com/kushalchawla/CaSiNo) · [CaSiNo paper](https://aclanthology.org/2021.naacl-main.254/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
