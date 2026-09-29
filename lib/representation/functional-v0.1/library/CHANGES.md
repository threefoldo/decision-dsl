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
