; Review probe scale-outside-options: mirroring works on positions, so the middle of 10/20/40 mirrors to 20.
; v0.2 computed 10+40-20 = 30, which is not an option.
; expect-status: ok
; expect-answers: 20
(decision rating
  (uses everyday-v4)
  (options on-scale (10 low) (20 middle) (40 high))
  (thing prior (rating 20))
  (thing target (relation opposite-of) (partner prior))
  (try use-the-related-statement)
  (answer-with (first-rule-that-answers))
  (predict (each item in target)))
