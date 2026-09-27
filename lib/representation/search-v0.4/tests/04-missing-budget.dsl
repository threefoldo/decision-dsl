; Review probe missing-budget: the only reading needs a budget the person never stated.
; v0.2 reported "no path"; the honest verdict is unresolved.
; expect-status: ok
; expect-answers: none
; expect-rule-status: unknown: needs the budget of person
; expect-outcome: unresolved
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
  (reads cheap as own-budget )
  (try meet-the-needs-then-lowest-running-cost)
  (answer-with (first-candidate-that-answers))
  (predict once))
(explain cheap-car (observed compact))
