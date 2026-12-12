import Std

namespace DecisionDSL.Theory

/-- Preserve the relation used by the authors, including the two marked variants. -/
inductive Relation where
  | influences | partOf | typeOf | influencesStar | positive | transitionsTo
  | negative | correlatesWith | mayInfluence | influencesPlus | hasAttribute
  deriving DecidableEq, Repr

structure Edge where
  source : String
  relation : Relation
  target : String
  deriving DecidableEq, Repr

/-- Published OBMS screening decision. Four predecessors are integrated in theory 80. -/
inductive Status where
  | graph | integratedIn80 | descriptive | autonomic
  deriving DecidableEq, Repr

structure Theory where
  number : Nat
  title : String
  status : Status
  constructs : List String
  claims : List Edge

/-- Which specific links in this theory could connect a supplied observation to a target? -/
def directReasons (theory : Theory) (observed : List String) (target : String) : List Edge :=
  theory.claims.filter fun e => observed.contains e.source && e.target == target

theorem directReasons_grounded (t : Theory) (facts : List String) (target : String) (e : Edge)
    (h : e ∈ directReasons t facts target) : e ∈ t.claims ∧ e.source ∈ facts ∧ e.target = target := by
  simpa [directReasons, Bool.and_eq_true] using h

end DecisionDSL.Theory
