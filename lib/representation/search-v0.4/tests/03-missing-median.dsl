; Review probe missing-median: without the median income the rule cannot place the person.
; v0.2 answered more-or-less-satisfied from the otherwise branch.
; expect-status: ok
; expect-answers: none
; expect-rule-status: unknown: needs the median-income of population
; expect-outcome: unresolved
(decision financial-satisfaction
  (uses everyday-v4)
  (asks "So far as you and your family are concerned, would you say that you are pretty well satisfied with your present financial situation, more or less satisfied, or not satisfied at all?")
  (options pretty-well-satisfied more-or-less-satisfied not-satisfied-at-all)
  (person (age 41)
          (degree "bachelor's")
          (work "working full time")
          (hours-per-week 46)
          (income "$75,000 to $89,999")
          (region northeast)
          (financial-situation-lately better))
  (population (income-brackets-in-order "under $1,000" "$1,000 to $2,999" "$3,000 to $3,999" "$4,000 to $4,999" "$5,000 to $5,999" "$6,000 to $6,999" "$7,000 to $7,999" "$8,000 to $9,999" "$10,000 to $12,499" "$12,500 to $14,999" "$15,000 to $17,499" "$17,500 to $19,999" "$20,000 to $22,499" "$22,500 to $24,999" "$25,000 to $29,999" "$30,000 to $34,999" "$35,000 to $39,999" "$40,000 to $49,999" "$50,000 to $59,999" "$60,000 to $74,999" "$75,000 to $89,999" "$90,000 to $109,999" "$110,000 to $129,999" "$130,000 to $149,999" "$150,000 to $169,999" "$170,000 or over"))
  (group "same income bracket, surveyed in 2022 and 2024" (people 474)
    (share more-or-less-satisfied 0.515) (share not-satisfied-at-all 0.268) (share pretty-well-satisfied 0.217))
  (try compare-income-with-the-middle)
  (answer-with (first-rule-that-answers))
  (predict once))
(explain financial-satisfaction (observed more-or-less-satisfied))
