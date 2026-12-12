import DecisionPrinciples.Foundations.Choice

namespace DecisionDSL.Basic

/-- For any feasible allocation of the unknown mass, its contribution is at
least total unknown mass times the least utility. Concentrating it at that
utility attains the bound. Here each pair is (probability mass, utility). -/
theorem residualMassLowerBound (floor : Rat) (allocation : List (Rat × Rat))
    (feasible : ∀ t ∈ allocation, 0 ≤ t.1 ∧ floor ≤ t.2) :
    (allocation.map Prod.fst).sum * floor ≤ (allocation.map fun t => t.1 * t.2).sum := by
  induction allocation with
  | nil => simp
  | cons t rest ih =>
    have ht := feasible t (by simp)
    have hfirst := Rat.mul_le_mul_of_nonneg_left ht.2 ht.1
    have hrest := ih (fun u hu => feasible u (by simp [hu]))
    simp only [List.map_cons, List.sum_cons, Rat.add_mul]
    exact Rat.le_trans (Rat.add_le_add_right.mpr hfirst) (Rat.add_le_add_left.mpr hrest)

theorem residualMassBoundAttained (mass floor : Rat) :
    (([(mass, floor)] : List (Rat × Rat)).map fun t => t.1 * t.2).sum = mass * floor := by
  simp [Rat.add_zero]

end DecisionDSL.Basic
