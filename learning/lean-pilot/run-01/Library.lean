import Ratings
open Ratings
theorem learned_priority {a b : Row} (h : score .validityOrder a > score .validityOrder b) : Favors .priority a b := Favors.via .validityOrder Uses.firstDifference h
#print axioms learned_priority
