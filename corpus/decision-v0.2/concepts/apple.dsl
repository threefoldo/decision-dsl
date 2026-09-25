(decision-model
 association-and-observation
 (version "decision-v0.2")
 (dimension color "Observed apple color category" (nominal green red yellow))
 (dimension taste "Observed taste category in this simplified account" (nominal sour sweet bitter))
 (concept
  apple
  (dimensions color taste)
  (basis "APPLE is attributed, not inferred from color or taste")
  (expectation
   green-sour
   (when color green)
   (then taste sour)
   (warrant
    "Book chapter 5 pp.70-72 motivates qualitative green-apple sourness; this instance and rule realization are authored")))
 (bind
  fruit
  (instance apple (source "Authored case: attributed APPLE and observed green") (color green) (taste ?)))
 (bind
  tasted
  (call
   observe
   fruit
   (label taste)
   (value taste sweet)
   (text "Authored later observation of this same unchanged apple")))
 (query concept-contract apple)
 (query before fruit)
 (query expectation (call expect fruit (label green-sour)))
 (query after tasted)
 (query revised-expectation (call expect tasted (label green-sour)))
 (query original-expectation (call expect fruit (label green-sour)))
 (query
  conflicting-observation
  (call
   observe
   tasted
   (label taste)
   (value taste sour)
   (text "Deliberately conflicting observation; retraction policy absent")))
 (query unsupported-probability (call probability fruit (label green-sour)))
 (query unsupported-cause (call cause fruit (label green-sour))))
