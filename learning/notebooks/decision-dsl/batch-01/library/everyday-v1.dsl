; The batch-01 reasoning rules, rewritten from Racket code into the DSL itself.
; Every rule here was a Racket function in batch-dsl.rkt. Here each is a plain-words statement plus an
; expression built from a small set of operations (see ../RULES-IN-DSL.md). The interpreter
; (rule-dsl.rkt) contains no code for any particular rule.
(library everyday-v1

  ;; ---------------------------------------------------------------- measures: named quantities
  (measure (net t)
    (minus (the won of t) (the lost of t)))
  (measure (draws-from d)
    (those t in (earlier-trials) where (is (the deck of t) d)))
  (measure (average-net d)
    (average (net t) for t in (draws-from d)))
  (measure (usual-win d)
    (average (the won of t) for t in (draws-from d)))
  (measure (features-in-common a b)
    (count f in (features) where (is (the f of a) (the f of b))))

  ;; ---------------------------------------------------------------- meanings of vague words (programs may re-read them)
  (meaning (big-loss t)
    (more-than (the lost of t) (times 2 (usual-win (the deck of t)))))
  (meaning (most-people-like-me g)
    (at-least (people-in g) 1))
  (meaning (answered-as-opposites c)
    (at-most (distance (rating-of (first-of c)) (mirror (rating-of (second-of c)) on the-scale)) 1))

  ;; ---------------------------------------------------------------- rules
  (rule least-shared-features
    (says "The odd one out is the option that shares the fewest features with the other options.")
    (answer (the option with the least (total (features-in-common option x) for x in (other-options option)))))

  (rule side-with-the-group
    (says "Choose what most people in the group chose, if the group counts as people like me.")
    (needs the-group)
    (answer (if (applies most-people-like-me the-group)
                (the option with the most (share-of option in the-group))
                no-answer)))

  (rule stay-after-a-gain-switch-after-a-loss
    (says "Repeat the last deck after a net gain; after a net loss, move to the other deck with the best average so far.")
    (needs earlier-trials)
    (answer (if (at-least (net (last-trial)) 0)
                (the deck of (last-trial))
                (the option with the most (average-net option)
                     among (other-options (the deck of (last-trial)))
                     breaking ties by listed order))))

  (rule prefer-the-best-average-so-far
    (says "Choose the deck with the best average result so far.")
    (needs earlier-trials)
    (answer (the option with the most (average-net option) breaking ties by listed order)))

  (rule avoid-decks-with-a-big-loss
    (says "Among decks that have not yet given a big loss, choose the one with the best average so far.")
    (needs earlier-trials)
    (answer (the option with the most (average-net option)
                 among (those d in (tried-options) where (none t in (draws-from d) where (applies big-loss t)))
                 otherwise-among (options)
                 breaking ties by listed order)))

  (rule compare-with-own-past
    (says "One step more satisfied than the group's usual answer if finances got better lately; one step less if worse.")
    (needs financial-situation-lately the-group)
    (answer (with (usual (result-of side-with-the-group))
              (cond ((is (fact financial-situation-lately) better) (one-step earlier-than usual))
                    ((is (fact financial-situation-lately) worse) (one-step later-than usual))
                    (otherwise usual)))))

  (rule compare-income-with-the-middle
    (says "Two or more income brackets above the middle: the first answer; two or more below: the last; otherwise the middle one.")
    (needs income)
    (answer (with (brackets (population income-brackets-in-order))
              (with (d (minus (position-of (fact income) in brackets)
                              (position-of (population median-income) in brackets)))
                (cond ((at-least d 2) (option-number 1))
                      ((at-most d -2) (last-option))
                      (otherwise (option-number 2)))))))

  (rule use-the-related-statement
    (says "Rate a statement as its related statement was rated: mirrored on the scale if it is the opposite, the same if it means the same.")
    (needs related-statement)
    (answer (if (is (relation-of statement) opposite-of)
                (mirror (rating-of (partner-of statement)) on the-scale)
                (rating-of (partner-of statement))))))
