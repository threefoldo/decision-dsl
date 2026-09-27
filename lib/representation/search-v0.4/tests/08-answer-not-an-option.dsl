; A rule whose result is not one of the options is reported as invalid, not as an answer.
; expect-status: ok
; expect-answers: none
; expect-rule-status: invalid: 30 is not an option
(decision rating
  (uses "tests/libraries/off-scale.dsl")
  (options on-scale (10 low) (20 middle) (40 high))
  (thing prior (rating 20))
  (thing target (relation opposite-of) (partner prior))
  (try add-ten)
  (answer-with (first-rule-that-answers))
  (predict (each item in target)))
