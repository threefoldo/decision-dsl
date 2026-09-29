# Review: general-v5 (released under standing instruction; review pending)

2026-09-28 · skill `decision-library-update` · input: the gaps of pilot 03 (on v4) and pilot 02 (on v3), 40
conversations, no outcome read. No v4 rule is changed. Check: 0 errors. Warnings are only for vocabulary no rule
reads.

## Rules

| | Gap (decisions) | New person predicate | Rule | `elsewhere` |
|---|---|---|---|---|
| **L** | someone else's own gift as an example, with no "same situation" stated (8820, 19821, 20670, 20630; earlier 8880, 19330) | `(gave-example ?who ?kind)` | reason-from-an-example → `has-reason` | neighbours planting trees |
| **M** | moved by the need: guilt (3731), sadness (6281), "That is awful" (8820), a large need (18143), "when I know it is needed" (20630), accepting the stated need (15475) | `(moved-by-need person ?kind)` | reason-from-need → `has-reason` | helping a struggling friend move |
| **R** | requiring a property this option's goal lacks: local (5886), Christian-based (5278), children at home first (18621) | `(requires person ?property)`; world `(has-property ?goal ?property)` | unmet-requirement → `ruled-out`, when the goal is not stated to have the property | a shopper who buys only local goods |

**A caution about R.** The world facts give the goal's properties, and an unstated property counts as absent. So
extraction must write `requires` only for a property the words say this option lacks, never for one it meets.

## Vocabulary with no rule (facts are recorded whether or not a rule reads them)

- `rejects`: rejects a claim, reason, source or request (4019, 4345, 18036, 16506, 17655, 18642).
- `leaves-undecided`: leaves without stating a choice (5278, 16932, 20832, 13762).
- `takes-task-as`: takes the task to be something else (13822, 13762, 20832).
- `names-amount`: names an amount none of the options is (11156, 19821, 20670).
- `approves`: approves of the recipient without committing (4019, 11607, 15125, 17738).

## Traces (`draft-general-v5-traces/`)

| | Decision | New fact (words) | v4 | v5 |
|---|---|---|---|---|
| R | 5886 | "I'd rather donate locally" | give nothing, 1 chain | give nothing, 4 agreeing chains without hypotheses, 2 of them through unmet-requirement |
| M | 3731 | "I feel guilty knowing how others in other countries are less fortunate." | donate a little | adds reason-from-need → affordable → choose, without hypotheses |
| L | 20630 | persuader: "$1 for now" | donate a little | adds reason-from-an-example → affordable → choose, without hypotheses |

## Not candidates

Size of a gift within the options: several decisions, but they differ in kind, and the statement constraint now
settles size where a statement exists. Also: a preference for other recipients (4345, 18935); a personal connection
(18935); finishing the setting (14897); rapport (17738).
