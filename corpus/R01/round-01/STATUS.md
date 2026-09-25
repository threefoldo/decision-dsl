# R01 round-01 status

The 30-case stratified SATFIN corpus is acquired and audited. The sample contains ten cases for
each recorded SATFIN code (1, 2, 3), with answers stored separately in `answers-heldout.jsonl`.
Every selected row lacks process evidence beyond the survey profile and answer. The process-record
stage therefore records explicit gaps and makes no reasoning-recovery claim.

Next executable step: generate concrete Racket process hypotheses from these records, with any
unsupported operation quarantined and the held-out answers unavailable to synthesis.
