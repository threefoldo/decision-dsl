# functional-v0.2 pilot 02: the v9 layers on conversations nobody has read

Written 2026-09-29, before generation. No outcome is read.

- **Library:** `pfg-donation-v2`, which extends `giving-v2`, which extends `general-v9`; frozen.
- **Phase 2:** instructions from `instructions.py pfg-donation-v2`. They add pilot 01's two corrections: a met
  requirement is a belief, and distrust of a kind of recipient is `distrusts`.
- **Conversations:** 20, `random.Random(20261011)`, excluding everything read before.
- **Phase 1:** identical to all earlier pilots.
- **Run:** `pipeline.py run pfg-donation-v2`.
- **Expected:** statements explained ≥ 90%, and ≥ 75% of those without an uncertain reading (the Milestone 1 bars);
  every record passing every check.
