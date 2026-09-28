; Illustrative library for process test 03, proposed by claude-sonnet-5 from 30 unscored PersuasionForGood
; conversations (prompt sha256 bd0ecf81992d3627). Untested.
(library donation-illustrative-v1
  (rule commit-to-explicit-amount
    (says "A persuadee who names a specific dollar amount will actually donate that amount; one who says zero gives nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the stated-amount of person))
    (answer (cond ((is (the stated-amount of person) specific) donate)
                  ((is (the stated-amount of person) zero) give-nothing)
                  (otherwise no-answer))))
  (rule explicit-refusal-wins
    (says "Explicit refusal to donate predicts giving nothing regardless of other talk.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the refusal-language of person))
    (answer (cond ((is (the refusal-language of person) explicit-no) give-nothing)
                  (otherwise no-answer))))
  (rule financial-strain-blocks-giving
    (says "Someone who expresses genuine financial strain will not donate, even if they express sympathy for the cause.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the money-worry of person))
    (answer (cond ((is (the money-worry of person) expressed) give-nothing)
                  (otherwise no-answer))))
  (rule deferral-means-no
    (says "A person who defers action to research later or a future date does not donate now.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the deferred-to-future of person))
    (answer (cond ((is (the deferred-to-future of person) yes) give-nothing)
                  (otherwise no-answer))))
  (rule habitual-donors-continue
    (says "A person who already describes themselves as a regular charitable donor will extend that habit to this request; a stated non-donor will not.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the prior-giving of person))
    (answer (cond ((is (the prior-giving of person) regular-donor) donate)
                  ((is (the prior-giving of person) non-donor) give-nothing)
                  (otherwise no-answer))))
  (rule distrust-blocks-donation
    (says "Expressed doubt about whether the charity or the donation process is legitimate leads to giving nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the skepticism of person))
    (answer (cond ((is (the skepticism of person) doubts-impact) give-nothing)
                  (otherwise no-answer))))
  (rule enthusiasm-predicts-donation
    (says "High enthusiasm and warmth toward the cause predicts an eventual donation; low enthusiasm or reluctance predicts giving nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the enthusiasm of person))
    (answer (cond ((is (the enthusiasm of person) high) donate)
                  ((is (the enthusiasm of person) low) give-nothing)
                  (otherwise no-answer))))
  (rule amount-trumps-worry
    (says "Even someone who mentions money worries will still donate if they eventually state a concrete amount; otherwise financial worry wins out.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the stated-amount of person) (the money-worry of person))
    (answer (if (is (the stated-amount of person) specific)
                donate
                (if (is (the money-worry of person) expressed)
                    give-nothing
                    no-answer))))
  (rule polite-decline-or-delay
    (says "A person who explicitly refuses or repeatedly defers the decision ultimately gives nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the refusal-language of person) (the deferred-to-future of person))
    (answer (if (either (is (the refusal-language of person) explicit-no)
                        (is (the deferred-to-future of person) yes))
                give-nothing
                no-answer)))
  ;; ---------------------------------------------------------------- appended from everyday-v4, for the fallback
  (meaning (most-people-like-me g)
    (reading any-group-with-people
      (source "illustrative default: any group with at least one person counts")
      (at-least (the people of g) 1)))
  (rule side-with-the-group
    (says "Choose what most people in the group chose, if the group counts as people like me.")
    (source "illustrative: written for batch 01; conformity to a reference group")
    (needs the-group)
    (answer (if (applies most-people-like-me the-group)
                (the option with the most (the share of option in the-group))
                no-answer))))
