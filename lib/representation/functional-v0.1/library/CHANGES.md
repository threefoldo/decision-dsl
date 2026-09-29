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
