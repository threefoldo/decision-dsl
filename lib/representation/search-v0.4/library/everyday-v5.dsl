; Everyday reasoning library for grammar search-v0.4, version 5: everyday-v4 unchanged, plus one rule written for the
; first test of design process-v0.1 (design/process-v0.1/DESIGN.md), fixed before that test's outcomes were read.
; Illustrative: none of these entries is yet drawn from the three books with a page location; each source says
; where the entry actually came from.
(library everyday-v5

  ;; ---------------------------------------------------------------- relations a program may declare between statements
  (relation opposite-of
    (source "IPIP scoring keys: a reverse-keyed statement measures the same trait as its partner, in the opposite direction"))
  (relation same-meaning-as
    (source "IPIP scoring keys: two statements keyed in the same direction for the same trait"))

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

  ;; ---------------------------------------------------------------- meanings: vague words, each with named readings
  ;; The first reading is used unless the program selects others with (reads WORD as READING ...).
  (meaning (weight f)
    (reading every-feature-counts-the-same
      (source "illustrative default: no feature is known to matter more")
      1))

  (meaning (big-loss t)
    (reading more-than-k-times-the-usual-win (given k)
      (source "illustrative: a loss is big when it exceeds k times what the deck usually pays; k is chosen by the program")
      (more-than (the lost of t) (times k (usual-win (the deck of t))))))

  (meaning (most-people-like-me g)
    (reading any-group-with-people
      (source "illustrative default: any group with at least one person counts")
      (at-least (the people of g) 1))
    (reading at-least-n-people-and-a-majority (given n share)
      (source "illustrative: a group counts when it has at least n people and one answer holds more than the given share")
      (both (at-least (the people of g) n) (more-than (largest share in g) share))))

  (meaning (answered-as-opposites c)
    (reading within-one-of-the-mirror
      (source "illustrative: the two answers to a declared opposite pair are within one scale step of mirror images")
      (both (is (the relation of c) opposite-of)
            (at-most (distance (position-of (the rating of (the first of c)) in the-scale)
                               (position-of (mirror (the rating of (the second of c)) on the-scale) in the-scale))
                     1))))

  (meaning (cheap o)
    (reading own-budget
      (source "Foundation v2.4, section 4: the person's own stated budget, the most specific level")
      (at-most (the price of o) (the budget of person)))
    (reading group-typical-price
      (source "Foundation v2.4, section 4: the typical price paid by the person's group")
      (at-most (the price of o) (the typical-price of the-group)))
    (reading population-typical-price
      (source "Foundation v2.4, section 4: the typical price paid in the whole population")
      (at-most (the price of o) (the typical-price of population))))

  (meaning (salient-features)
    (reading edible-living-powered
      (source "written 2026-09-27 from batch-01 sample 03's miss, fixed before batch 02 was drawn")
      (list edible living powered)))

  (meaning (alone-on f o)
    (reading no-other-option-shares-it
      (source "illustrative: an option is alone on a feature when no other option has the same value")
      (none x in (options except o) where (is (the f of x) (the f of o)))))

  (meaning (answers-follow-meanings)
    (reading at-least-three-checks-hold
      (source "illustrative: written for batch 01; three of the four opposite-pair checks")
      (at-least (count c in (all check) where (applies answered-as-opposites c)) 3)))

  ;; ---------------------------------------------------------------- rules
  (rule least-shared-features
    (says "The odd one out is the option that shares the fewest features with the other options.")
    (source "illustrative: written for batch 01 (odd-one-out samples)")
    (answer (the option with the least (total (features-in-common option x) for x in (options except option)))))

  (rule side-with-the-group
    (says "Choose what most people in the group chose, if the group counts as people like me.")
    (source "illustrative: written for batch 01; conformity to a reference group")
    (needs the-group)
    (answer (if (applies most-people-like-me the-group)
                (the option with the most (the share of option in the-group))
                no-answer)))

  (rule stay-after-a-gain-switch-after-a-loss
    (says "Repeat the last deck after a net gain; after a net loss, move to the other deck with the best average so far.")
    (source "illustrative: written for batch 01 (card-deck samples); win-stay, lose-shift")
    (needs (latest (earlier events)))
    (answer (with (last-draw (latest (earlier events)))
              (if (at-least (net last-draw) 0)
                  (the deck of last-draw)
                  (the option with the most (average-net option)
                       among (options except (the deck of last-draw))
                       breaking ties by listed order)))))

  (rule prefer-the-best-average-so-far
    (says "Choose the deck with the best average result so far.")
    (source "illustrative: written for batch 01 (card-deck samples)")
    (needs (latest (earlier events)))
    (answer (the option with the most (average-net option) breaking ties by listed order)))

  (rule avoid-decks-with-a-big-loss
    (says "Among decks that have not yet given a big loss, choose the one with the best average so far.")
    (source "illustrative: written for batch 01 (card-deck samples)")
    (needs (latest (earlier events)))
    (answer (the option with the most (average-net option)
                 among (those d in (options) where (both (tried d) (none t in (draws-from d) where (applies big-loss t))))
                 otherwise-among (options)
                 breaking ties by listed order)))

  (rule compare-with-own-past
    (says "One step more satisfied than the group's usual answer if finances got better lately; one step less if worse.")
    (source "illustrative: written for batch 01 (GSS satisfaction sample)")
    (needs the-group (the financial-situation-lately of person))
    (answer (with (usual (result-of side-with-the-group))
              (cond ((is (the financial-situation-lately of person) better) (one-step earlier-than usual))
                    ((is (the financial-situation-lately of person) worse) (one-step later-than usual))
                    (otherwise usual)))))

  (rule compare-income-with-the-middle
    (says "Two or more income brackets above the middle: the first answer; two or more below: the last; otherwise the middle one.")
    (source "illustrative: written for batch 01 (GSS satisfaction sample)")
    (needs (the income of person) (the median-income of population) (the income-brackets-in-order of population))
    (answer (with (brackets (the income-brackets-in-order of population))
              (with (d (minus (position-of (the income of person) in brackets)
                              (position-of (the median-income of population) in brackets)))
                (cond ((at-least d 2) (option number 1))
                      ((at-most d -2) (last option))
                      (otherwise (option number 2)))))))

  (rule use-the-related-statement
    (says "Rate a statement as its related statement was rated: mirrored on the scale if it is the opposite, the same if it means the same.")
    (source "illustrative: written for batch 01 (IPIP samples), from the IPIP scoring keys")
    (needs (the partner of item) (the relation of item))
    (answer (cond ((is (the relation of item) opposite-of) (mirror (the rating of (the partner of item)) on the-scale))
                  ((is (the relation of item) same-meaning-as) (the rating of (the partner of item)))
                  (otherwise no-answer))))

  (rule meet-the-needs-then-lowest-running-cost
    (says "Among the options that are cheap and seat the household, choose the one with the lowest running cost.")
    (source "illustrative: the cheap-car example of Foundation v2.4, section 4")
    (needs (the household-size of person))
    (answer (the option with the least (position-of (the running-cost of option) in (list low medium high))
                 among (those o in (options) where (both (applies cheap o)
                                                         (at-least (the seats of o) (the household-size of person)))))))

  (rule odd-on-a-salient-feature
    (says "If exactly one option differs from the other two on a salient feature (checked in order), it is the odd one out.")
    (source "written 2026-09-27 from batch-01 sample 03's miss, fixed before batch 02 was drawn")
    (answer (with (f (earliest (those f in (applies salient-features)
                                 where (is (count o in (options) where (applies alone-on f o)) 1))))
              (if f
                  (earliest (those o in (options) where (applies alone-on f o)))
                  no-answer))))

  (rule keep-to-the-same-deck
    (says "Draw again from the deck drawn last, whatever it paid.")
    (source "written 2026-09-27 from batch-01 sample 04's miss, fixed before batch 02 was drawn")
    (needs (latest (earlier events)))
    (answer (the deck of (latest (earlier events)))))

  (rule try-the-least-tried-deck
    (says "Draw from the deck drawn least often so far.")
    (source "written 2026-09-27 from batch-01 sample 05's miss, fixed before batch 02 was drawn")
    (needs (latest (earlier events)))
    (answer (the option with the least (count t in (draws-from option) where #t) breaking ties by listed order)))

  (rule keep-a-stated-promise
    (says "A firm promise to donate is kept; a clear refusal gives nothing; a tentative promise decides nothing.")
    (source "written 2026-09-27 for batch 02 (PersuasionForGood), before any conversation was read")
    (needs (the commitment of person))
    (answer (cond ((is (the commitment of person) firm) donate-as-said)
                  ((is (the commitment of person) refused) give-nothing)
                  (otherwise no-answer))))

  ;; ---------------------------------------------------------------- added for design process-v0.1, first test
  (rule a-hedged-or-revised-promise-is-not-kept
    (says "A promise that is hedged, or whose amount was revised down, is not kept; a firm unrevised promise is kept; a refusal gives nothing.")
    (source "written 2026-09-27 from batch-02 sample 11 (PersuasionForGood conversation 14454); fixed before the outcomes of the process-v0.1 test were read")
    (needs (the commitment of person) (the amount-revised of person))
    (answer (cond ((is (the commitment of person) refused) give-nothing)
                  ((is (the commitment of person) none) no-answer)
                  ((either (is (the commitment of person) tentative) (is (the amount-revised of person) yes)) give-nothing)
                  ((is (the commitment of person) firm) donate-as-said)
                  (otherwise no-answer)))))
