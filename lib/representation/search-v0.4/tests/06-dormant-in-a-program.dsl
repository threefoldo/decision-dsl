; The same probe written in a program: rejected, since programs cannot write readings at all.
; expect-status: rejected
; expect-reason: expected (reads WORD as READING ...)
(decision cheap-car
  (uses everyday-v4)
  (asks "Which car does Maya buy? She said: I need a cheap car to get to work. We have two kids.")
  (options suv minivan compact sedan)
  (person (household-size 4) (commute daily) (income-bracket "50-60k"))
  (thing suv     (price 38000) (seats 7) (running-cost high))
  (thing minivan (price 12000) (seats 7) (running-cost high))
  (thing compact (price 9000)  (seats 5) (running-cost low))
  (thing sedan   (price 15000) (seats 5) (running-cost medium))
  (group "households earning 50-60k who bought a car last year" (by income-bracket) (typical-price 14000))
  (population (typical-price 20000))
  (reads (weight f) as (if #t 1 (misspelled-operation f)))
  (try meet-the-needs-then-lowest-running-cost)
  (answer-with (first-candidate-that-answers))
  (predict once))
