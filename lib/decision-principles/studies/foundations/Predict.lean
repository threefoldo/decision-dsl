import Lean
import DecisionPrinciples.Foundations.Choice
import DecisionPrinciples.Foundations.Inference
open Lean DecisionDSL.Basic

namespace Study

abbrev Term := Rat × Option Rat
abbrev Read := Except String

def required {α : Type} (x : Option α) (msg : String) : Read α :=
  match x with
  | some v => .ok v
  | none => .error msg

def rational (s : String) : Read Rat := do
  match s.splitOn "/" with
  | [n] => return ((← required n.toInt? "integer") : Rat)
  | [n,d] =>
    let den ← required d.toNat? "denominator"
    if den == 0 then throw "zero denominator"
    return ((← required n.toInt? "numerator") : Rat) / (den : Rat)
  | _ => throw "bad rational"

def atIndex (j : Json) (i : Nat) := j.getArrVal? i
def q (j : Json) : Read Rat := j.getStr? >>= rational

def terms (j : Json) : Read (List Term) := do
  (← j.getArr?).toList.mapM fun pair => do
    let value ← q (← atIndex pair 0)
    let p ← atIndex pair 1
    return (value, ← if p == Json.null then pure none else some <$> q p)

def output (name : String) (a b : Option Rat) : String × Json :=
  let pick := match a,b with
    | some x, some y => if x>y then "L" else if x<y then "R" else "="
    | _,_ => "?"
  (name, toJson [(a.map toString).getD "?", (b.map toString).getD "?", pick])

def risk (a b : List Term) : List (String × Json) := Id.run do
  let known := fun (xs : List Term) => xs.mapM fun (v,p) => p.map fun mass => (v,mass)
  let ev := fun (v : Rat → Rat) (xs : List Term) => (known xs).bind (expectedUtility v)
  let support := fun (xs : List Term) => (xs.filter (fun t => t.2 != some 0)).map Prod.fst
  -- Transparent illustrative inverse-S curve: w(p)=(p+1/4)/(3/2) for interior p,
  -- with the two endpoints fixed. No population parameters are claimed.
  let weight := fun (p : Rat) => if p==0 || p==1 then p else (p+1/4)/(3/2)
  let cpt := fun xs => (known xs).bind (cumulativeProspect 0 (lossValue 0 2) weight weight)
  return [output "expected" (ev id a) (ev id b),
          output "leastFavorable" (residualExpectation .leastFavorable id a) (residualExpectation .leastFavorable id b),
          output "equalUnknownMass" (residualExpectation .equalMass id a) (residualExpectation .equalMass id b),
          output "loss2" (ev (lossValue 0 2) a) (ev (lossValue 0 2) b),
          output "cumulative" (cpt a) (cpt b),
          output "maximin" (maximin (support a)) (maximin (support b)),
          output "maximax" (maximax (support a)) (maximax (support b))]

def timed (a b : Json) : Read (List (String × Json)) := do
  let x ← q (← atIndex a 0)
  let y ← q (← atIndex b 0)
  let t ← (← atIndex a 1).getNat?
  let u ← (← atIndex b 1).getNat?
  return [output "undiscounted" x y, output "exponential" (exponential (9/10) t x) (exponential (9/10) u y),
          output "hyperbolic" (hyperbolic (1/9) t x) (hyperbolic (1/9) u y),
          output "presentBias" (presentBias (4/5) (9/10) t x) (presentBias (4/5) (9/10) u y)]

def explore (a b : List Rat) (long : Bool) : List (String × Json) := Id.run do
  let bonus : Rat := if long then 4 else 0
  let valued := fun (xs : List Rat) => (mean xs).map fun m => directedExploration m (1/(xs.length : Rat)) bonus
  return [output "sampleMean" (mean a) (mean b), output "directed" (valued a) (valued b),
          output "mostRecent" a.getLast? b.getLast?]

def infer (j : Json) : Read Json := do
  let a ← j.getObjVal? "left"
  let b ← j.getObjVal? "right"
  let family ← (← j.getObjVal? "family").getStr?
  let rules ← match family with
    | "risk" => pure (risk (← terms a) (← terms b))
    | "time" => timed a b
    | "explore" => pure (explore (← (← a.getArr?).toList.mapM q)
                               (← (← b.getArr?).toList.mapM q) (← (← j.getObjVal? "long").getBool?))
    | _ => throw "unknown task"
  return Json.mkObj rules
end Study

def main (args : List String) : IO Unit := do
  let [file] := args | throw (IO.userError "pass a masked JSONL file")
  for line in (← IO.FS.lines file) do
    match (Json.parse line >>= Study.infer) with
    | .error msg => throw (IO.userError msg)
    | .ok result => IO.println result.compress
