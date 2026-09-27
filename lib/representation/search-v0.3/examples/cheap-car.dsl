; The cheap-car illustration from the search-v2.4 notebooks (Foundation v2.4, §4), in grammar v0.3.
; Figures are illustrative. "Cheap" has three readings, most specific first: her own budget, her group's
; typical price, the population's typical price. The search tries them in that order.
(decision cheap-car
  (uses everyday-v3)
  (asks "Which car does Maya buy? She said: I need a cheap car to get to work. We have two kids.")
  (options suv minivan compact sedan)
  (person (household-size 4) (commute daily) (income-bracket "50-60k"))
  (thing suv     (price 38000) (seats 7) (running-cost high))
  (thing minivan (price 12000) (seats 7) (running-cost high))
  (thing compact (price 9000)  (seats 5) (running-cost low))
  (thing sedan   (price 15000) (seats 5) (running-cost medium))
  (group "households earning 50-60k who bought a car last year" (by income-bracket) (typical-price 14000))
  (population (typical-price 20000))
  (reads (cheap o) as (at-most (the price of o) (the budget of person)))
  (reads (cheap o) as (at-most (the price of o) (the typical-price of the-group)))
  (reads (cheap o) as (at-most (the price of o) (the typical-price of population)))
  (try meet-the-needs-then-lowest-running-cost)
  (answer-with (first-candidate-that-answers))
  (predict once))
