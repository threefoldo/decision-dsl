# Library changes

Released versions are never edited; a change is a new file. How to change the library: the skill
`.claude/skills/decision-library-update`. Check a version with `python3 check_library.py general-vN`.

## general-v1 · 2026-09-28

- 11 rules, written by hand from three conversations (1154, 2083, 4365; design/functional-v0.1/NOTE.md §3).
  Illustrative. It predates the maintenance process: no gap groups, no review.
- It fails the current check, because no rule has `(elsewhere ...)`. Warning: `puts-first` is declared and read by
  no rule.
- Pilot 01 (20 unseen conversations; learning/notebooks/decision-dsl/functional-v0.1-pilot-01/README.md) found
  six recurring gap groups. These are the input for general-v2.

## general-v2 · 2026-09-28

Approved by Norman after review ([draft-general-v2-REVIEW.md](draft-general-v2-REVIEW.md), with traces in
`draft-general-v2-traces/`). The input was pilot 01's recurring gaps, and no outcome was read.

- `(elsewhere ...)` is added to all 11 v1 rules.
- **A** `only-the-spare-part`, with person predicate `spare-only`: only a part of a resource is free.
  Decisions 12036, 15624, 18473.
- **B** `nothing-to-spare`, `keeping-it`, `withheld-is-not-free`, `withheld-parts-too`, with person predicates
  `none-to-spare` and `keeps`, and derived `withheld`. Decisions 12274, 14535, 17383.
- **C** `a-past-gift-is-giving-before`, `regular-giving-is-giving-before`, `reason-from-giving-before`, with person
  predicates `has-given-to` and `says-covered`, and derived `gave-before`. **Changed:** `already-covered` now needs
  `(says-covered person ?k)`; in v1 it read any regular giving as "need already met". Decisions 6831, 9226, 10246,
  12522, 17018, 19330, 19962.
- **D** `doubted-options-are-ruled-out`, with person predicate `doubts-effect`. Decisions 5987, 8880, 14149, 18852.
- **E** `reason-from-a-request`, with person predicate `asks-for`. Only the request still standing at the end is
  written. Decisions 12274, 14149, 15624, 17018, 18473, 19962.
- Rejected: none. Recorded, not candidates (fewer than 3 decisions): a small amount is enough; another charity
  first; a closed list of charities; a shared role; matching another's gift; spreading gifts; own country first.
- Check: 0 errors. Warning: `puts-first` is read by no rule.

## general-v3 · 2026-09-28

Approved by Norman after review ([draft-general-v3-REVIEW.md](draft-general-v3-REVIEW.md), with traces in
`draft-general-v3-traces/`). The input was the gaps of the 40 conversations extracted on general-v2 (pilot 01's
re-extraction and pilot 02), and no outcome was read. No v2 rule is changed.

- **F** `larger-not-needed`, with person predicate `small-is-enough`: a person who believes a small amount achieves
  the goal does not take the larger option. Decisions 4385, 6831, 3731, 13245, 18621, 19016.
- **G** `reason-from-trust`, with person predicate `believes-effective`. Decisions 4385, 16790, 17322, 17738,
  18764, 19016.
- **H** `reason-from-an-open-request`, with person predicate `asks-for-some`: a request that names no amount.
  Decisions 8880, 9226, 19962, 15475, 16790.
- **I** `reason-from-a-match`, with person predicate `offers-to-match`. Decisions 12522, 8094, 17655, 18642.
- **J** `partly-committed`, with person predicate `committed-elsewhere`: the whole is not free, and a small part may
  be. Decisions 17018, 6281, 17322, 18621.
- **Not adopted: K** (`requires-proof`). It overlapped D. Extraction writes `doubts-effect` instead when the person
  demands proof and has none.
- Check: 0 errors. Warning: `puts-first` is read by no rule.

## general-v4 · 2026-09-28

Approved by Norman. Five person predicates are added, and no rule is added or changed. Facts and preferences are
recorded whether or not a rule reads them. In pilot 03, 17221, "Is $2 ok?" (considering $2, perhaps worried it is too
little) and "I will use a money order" (how to pay) could only be forced into the wrong predicate or recorded as gaps.

- `considers`: the person is considering an option, not yet committed to it.
- `worries-too-little`: the person worries an option is not enough.
- `interested-in`: the person is interested in taking some option serving a goal.
- `asks-about`: the person asks about something before deciding.
- `pays-by`: how the person would pay.

Check: 0 errors. Warnings: `puts-first` and the five new predicates are read by no rule. They stay as vocabulary.

## general-v5 · 2026-09-28 · released under standing instruction; review pending

See [draft-general-v5-REVIEW.md](draft-general-v5-REVIEW.md) and `draft-general-v5-traces/`. The input was the gaps
of pilot 03 (on v4) and pilot 02 (on v3). No v4 rule is changed.

- **L** `reason-from-an-example`, with `gave-example`: someone else's gift to a kind of goal gives a reason.
- **M** `reason-from-need`, with `moved-by-need`.
- **R** `unmet-requirement`, with `requires` and world `has-property`: an option whose goal lacks a required property
  is ruled out.
- Vocabulary with no rule: `rejects`, `leaves-undecided`, `takes-task-as`, `names-amount`, `approves`.

## general-v6 · 2026-09-28 · released under standing instruction; review pending

From Milestone 1, round 1 (the unexplained statements of pilots 04 and 05; see
`design/functional-v0.1/MILESTONE-1-LOG.md`). No v5 rule is changed.
- **S** `reason-from-interest`: interest in helping a kind of goal gives a reason (11974, 18392, 9730, 14433, 13392,
  17221).
- **T** `withheld-reaches-parts`: withholding a whole withholds its parts at every depth. With the task's new world fact
  `(part-of task-pay money)`, "no money to spare" now reaches the task payment and its small part (9730; earlier
  14535, 10246, 4650).

## general-v7 · 2026-09-28 · released under standing instruction; review pending

From Milestone 1, round 2 (the gaps of pilots 06 and 07). No v6 rule is changed.
- **U** `limited-means`, with `means-limited`: the whole resource is not free, and a small part may be (19740, 20892,
  8489, 10534, 17425, 17201).
- **V** `reason-from-duty`, with `feels-duty` (10534, 8840, 20363).
- Vocabulary with no rule: `seldom-gives`, `rapport-with`, `holds-choice`.
- Rejected, with reasons in the milestone log:
  - approval as a reason, raised in 8 or more conversations: **flagged for Norman's review**;
  - someone else's claim that a small amount is enough;
  - questions as reasons.

## general-v8 → general-v9, with giving-v2 and pfg-donation-v2 · 2026-09-29 · released under standing instruction; review pending

functional-v0.2 layers. v8 made every person predicate declare its category, made approval a statement with
conflicts, and was run once (functional-v0.2 pilot 01). v9:
- narrows conflicts to the same object;
- adds `distrusts` (a belief) and `distrusted-recipients` (W).

See design/functional-v0.2/DESIGN.md §10.
