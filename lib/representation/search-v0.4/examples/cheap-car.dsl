; The cheap-car illustration from the search-v2.4 notebooks (Foundation v2.4, section 4), in grammar v0.4.
; Figures are illustrative. "Cheap" has three readings in library everyday-v4; the program selects all three,
; most specific first: her own budget, her group's typical price, the population's typical price.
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
  (reads cheap as own-budget group-typical-price population-typical-price)
  (try meet-the-needs-then-lowest-running-cost)
  (answer-with (first-candidate-that-answers))
  (predict once))
