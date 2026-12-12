import DecisionPrinciples.Foundations.Representation

namespace DecisionDSL.Basic

/-- A two-option explanation names the scoring principle and records the evidence
for its inputs. An exact tie or an unknown score leaves the direction open. -/
structure Comparison (α : Type) where
  principle : String
  premises : List (Claim String)
  score : α → Option Rat
  left : α
  right : α

def Comparison.conclusion {α : Type} (c : Comparison α) : Option α := do
  let a ← c.score c.left
  let b ← c.score c.right
  if a > b then some c.left else if b > a then some c.right else none

theorem Comparison.choosesRight {α : Type} (c : Comparison α) (a b : Rat)
    (hl : c.score c.left = some a) (hr : c.score c.right = some b) (h : a < b) :
    c.conclusion = some c.right := by
  simp [Comparison.conclusion, hl, hr, h, Rat.not_lt.mpr (Rat.le_of_lt h)]

theorem Comparison.tieOpen {α : Type} (c : Comparison α) (v : Rat)
    (hl : c.score c.left = some v) (hr : c.score c.right = some v) :
    c.conclusion = none := by simp [Comparison.conclusion, hl, hr]

end DecisionDSL.Basic
