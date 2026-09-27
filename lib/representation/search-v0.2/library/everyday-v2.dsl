; Everyday reasoning library for grammar search-v0.2: everyday-v1 plus a meaning of "cheap" and one purchase rule. Illustrative: written for verification batch 01,
; not yet drawn from the three books with source locations.
(library everyday-v2

  ;; ---------------------------------------------------------------- measures: named quantities
  (measure (net t)
    (minus (the won of t) (the lost of t)))
  (measure (draws-from d)
    (those t in (earlier events) where (is (the deck of t) d)))
  (measure (tried d)
    (at-least (count t in (draws-from d) where #t) 1))
  (measure (average-net d)
    (average (net t) for t in (draws-from d)))
  (measure (usual-win d)
    (average (the won of t) for t in (draws-from d)))
  (measure (features-in-common a b)
    (total (if (is (the f of a) (the f of b)) (applies weight f) 0) for f in (fields of a)))

  ;; ---------------------------------------------------------------- meanings: vague words a program may re-read
  (meaning (weight f)
    1)
  (meaning (big-loss t)
    (more-than (the lost of t) (times 2 (usual-win (the deck of t)))))
  (meaning (most-people-like-me g)
    (at-least (the people of g) 1))
  (meaning (answered-as-opposites c)
    (at-most (distance (the rating of (the first of c)) (mirror (the rating of (the second of c)) on the-scale)) 1))
  (meaning (cheap o)
    (at-most (the price of o) (the typical-price of population)))
  (meaning (answers-follow-meanings)
    (at-least (count c in (all check) where (applies answered-as-opposites c)) 3))

  ;; ---------------------------------------------------------------- rules
  (rule least-shared-features
    (says "The odd one out is the option that shares the fewest features with the other options.")
    (answer (the option with the least (total (features-in-common option x) for x in (options except option)))))

  (rule side-with-the-group
    (says "Choose what most people in the group chose, if the group counts as people like me.")
    (needs the-group)
    (answer (if (applies most-people-like-me the-group)
                (the option with the most (the share of option in the-group))
                no-answer)))

  (rule stay-after-a-gain-switch-after-a-loss
    (says "Repeat the last deck after a net gain; after a net loss, move to the other deck with the best average so far.")
    (needs (latest (earlier events)))
    (answer (with (last-draw (latest (earlier events)))
              (if (at-least (net last-draw) 0)
                  (the deck of last-draw)
                  (the option with the most (average-net option)
                       among (options except (the deck of last-draw))
                       breaking ties by listed order)))))

  (rule prefer-the-best-average-so-far
    (says "Choose the deck with the best average result so far.")
    (needs (latest (earlier events)))
    (answer (the option with the most (average-net option) breaking ties by listed order)))

  (rule avoid-decks-with-a-big-loss
    (says "Among decks that have not yet given a big loss, choose the one with the best average so far.")
    (needs (latest (earlier events)))
    (answer (the option with the most (average-net option)
                 among (those d in (options) where (both (tried d) (none t in (draws-from d) where (applies big-loss t))))
                 otherwise-among (options)
                 breaking ties by listed order)))

  (rule compare-with-own-past
    (says "One step more satisfied than the group's usual answer if finances got better lately; one step less if worse.")
    (needs the-group (the financial-situation-lately of person))
    (answer (with (usual (result-of side-with-the-group))
              (cond ((is (the financial-situation-lately of person) better) (one-step earlier-than usual))
                    ((is (the financial-situation-lately of person) worse) (one-step later-than usual))
                    (otherwise usual)))))

  (rule compare-income-with-the-middle
    (says "Two or more income brackets above the middle: the first answer; two or more below: the last; otherwise the middle one.")
    (needs (the income of person))
    (answer (with (brackets (the income-brackets-in-order of population))
              (with (d (minus (position-of (the income of person) in brackets)
                              (position-of (the median-income of population) in brackets)))
                (cond ((at-least d 2) (option number 1))
                      ((at-most d -2) (last option))
                      (otherwise (option number 2)))))))

  (rule use-the-related-statement
    (says "Rate a statement as its related statement was rated: mirrored on the scale if it is the opposite, the same if it means the same.")
    (needs (the partner of item))
    (answer (if (is (the relation of item) opposite-of)
                (mirror (the rating of (the partner of item)) on the-scale)
                (the rating of (the partner of item)))))

  (rule meet-the-needs-then-lowest-running-cost
    (says "Among the options that are cheap and seat the household, choose the one with the lowest running cost.")
    (needs (the household-size of person))
    (answer (the option with the least (position-of (the running-cost of option) in (list low medium high))
                 among (those o in (options) where (both (applies cheap o)
                                                         (at-least (the seats of o) (the household-size of person))))))))
