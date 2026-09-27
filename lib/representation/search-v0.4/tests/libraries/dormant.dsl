; Test library: a reading whose second branch misspells an operation. The branch never runs; v0.4 rejects the library anyway.
(library dormant
  (meaning (cheap o)
    (reading population-typical-price
      (source "test")
      (if #t (at-most (the price of o) (the typical-price of population)) (misspelled-operation o))))
  (rule meet-the-needs-then-lowest-running-cost
    (says "test")
    (source "test")
    (answer (the option with the least (position-of (the running-cost of option) in (list low medium high))
                 among (those o in (options) where (applies cheap o))))))
