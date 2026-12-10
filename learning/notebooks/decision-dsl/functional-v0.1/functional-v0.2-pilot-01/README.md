# functional-v0.2 pilot 01: case knowledge in categories, on conversations nobody has read

Written 2026-09-29, before generation. No outcome is read.

**What it tests.** Whether extraction can write case knowledge in v0.2's categories:
- facts are sorted into event, state, belief, preference, habit and bias;
- statements are hard constraints: the choice, and approval;
- events are fixed, and an uncertain reading of one takes an alternative;
- universal knowledge (rules, domain, scenario) comes from the layered library `pfg-donation-v1`, and extraction never
  writes it.

It also tests whether the Milestone 1 measures hold under v0.2.

**Method.**
- **Conversations:** 20, drawn with `random.Random(20261010)`, excluding every conversation read before (341).
- **Phase 1:** `PHASE1.md`, identical to the functional-v0.1 pilots; library-blind.
- **Phase 2:** `PHASE2.md`, written by `instructions.py pfg-donation-v1`, on a different subagent.
- **Run:** `pipeline.py run pfg-donation-v1`, on runtime `lib/representation/functional-v0.2`.

**Measured.**
- Records passing every check, now including categories, statements and events.
- Statements explained, and explained without an uncertain reading.
- Distinct paths, compared with the derivations.
- Paths failing an approval.
- Facts by category.

**Expected before running.**
- Explanation rates near Milestone 1's (93–94%; 80–86% without an uncertain reading).
- Fewer uncertain readings than round 3, because events are fixed.
- Some category errors in the first run: extraction has not written categories before.

## Results

See [DESIGN.md §10](../../../../design/functional-v0.2/DESIGN.md). On general-v8: 14/16 explained (88%), 12/14 without an uncertain reading. The same records on general-v9: 15/16 (94%), 13/15 (87%).
