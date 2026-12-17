import DecisionPrinciples.V1

/- Check the interaction slice before CaseTrace scores the full program.
   Input is an array of situations. No source, answer or text is needed. -/
open Lean DecisionDSL.Interaction

def main : IO Unit := do
  let input ← (← IO.getStdin).readToEnd
  let cases ← IO.ofExcept ((Json.parse input).bind (fromJson? (α := List (Situation String))))
  IO.println (toJson (cases.map compareOptions)).compress
