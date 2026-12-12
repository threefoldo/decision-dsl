import Std

namespace Ratings

abbrev Row := Vector Bool 4

inductive Criterion where
  | positives | validityOrder
  deriving Repr, DecidableEq

inductive Policy where
  | tally | priority
  deriving Repr, DecidableEq

-- Binary place values implement lexicographic comparison on four ordered votes.
-- They do not represent empirical weights or probabilities.
def score (c : Criterion) (r : Row) : Nat :=
  match c with
  | .positives => r.toList.count true
  | .validityOrder => r.toList.foldl (fun n bit => 2*n + bit.toNat) 0

inductive Uses : Policy → Criterion → Prop where
  | countVotes : Uses .tally .positives
  | firstDifference : Uses .priority .validityOrder

-- An explanation is conditional on the policy. Ties have no strict witness.
inductive Favors (p : Policy) (a b : Row) : Prop where
  | via (c : Criterion) : Uses p c → score c a > score c b → Favors p a b

theorem tieCannotFavor {p : Policy} {a : Row} : ¬ Favors p a a := by
  rintro ⟨c, _, h⟩
  exact (Nat.lt_irrefl _) h

theorem asymmetric {p : Policy} {a b : Row} (h : Favors p a b) : ¬ Favors p b a := by
  obtain ⟨_, u, h⟩ := h
  rintro ⟨_, v, t⟩
  cases u <;> cases v <;> exact (Nat.lt_asymm h t)

-- Check the binary score against an independent first-difference implementation
-- for every possible pair in the declared four-expert domain.
def row (a b c d : Bool) : Row := #v[a, b, c, d]
def allRows : List Row :=
  let bits := [false, true]
  bits.flatMap fun a => bits.flatMap fun b => bits.flatMap fun c => bits.map fun d => row a b c d

def lexWins (a b : Row) : Bool :=
  ((a.toList.zip b.toList).find? (fun (x,y) => x != y)).any Prod.fst

theorem allLexComparisons :
    allRows.length = 16 ∧ allRows.Nodup ∧
    (allRows.all fun a => allRows.all fun b =>
      decide (score .validityOrder a > score .validityOrder b) == lexWins a b) = true := by decide

#print axioms Ratings.tieCannotFavor
#print axioms Ratings.asymmetric
#print axioms Ratings.allLexComparisons
end Ratings
