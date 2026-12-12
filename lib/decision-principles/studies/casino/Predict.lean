import DecisionPrinciples

open DecisionDSL

namespace Casino

-- In every vector the coordinates are food, water and firewood. Amounts are
-- the first participant's share; the second gets the remainder of stock three.
def rankOrders : List (List Priority) :=
  [[.high, .medium, .low], [.high, .low, .medium], [.medium, .high, .low],
   [.low, .high, .medium], [.medium, .low, .high], [.low, .medium, .high]]

def offers : List (List Nat) := Id.run do
  let mut result := []
  for food in List.range 4 do
    for water in List.range 4 do
      for wood in List.range 4 do
        result := [food, water, wood] :: result
  return result

def rankCode : Priority → String
  | .high => "H"
  | .medium => "M"
  | .low => "L"

def encodeOffer (offer : List Nat) := String.join (offer.map toString)

def render (choices : List (List Nat)) :=
  String.intercalate "," (choices.map encodeOffer)

def predict (first second : List Priority) (giver : Option Party) :
    List (List Nat) × List (List Nat) × List (List Nat) := Id.run do
  let inputs := first.zip second
  let trades := offers.filter fun offer =>
    (inputs.zip offer).all fun ((a,b), quantity) =>
      (allocateByPriority 3 (some a) (some b)).all (fun d => d.first == quantity)
  let reciprocalRanks := (inputs.count (.high, .low) == 1) &&
                         (inputs.count (.low, .high) == 1) &&
                         (inputs.count (.medium, .medium) == 1)
  if !reciprocalRanks then return (trades, [], [])
  let divisions := evenDivisions 3
  let repayment := returnConcession giver divisions
  let acceptsMiddle := fun (choices : List Division) (offer : List Nat) =>
    (inputs.zip offer).all fun ((a,b), n) =>
      (a,b) != (.medium, .medium) || choices.contains ⟨n, 3-n⟩
  let balanced := trades.filter (acceptsMiddle divisions)
  let resolved := repayment.toList.flatMap fun d => balanced.filter (acceptsMiddle [d])
  return (trades, balanced, resolved)

end Casino

def main : IO Unit := do
  for a in Casino.rankOrders do
    for b in Casino.rankOrders do
      for (name, giver) in [("?", none), ("1", some Party.first), ("2", some Party.second)] do
        let (trade, balanced, full) := Casino.predict a b giver
        let cols := [String.join (a.map Casino.rankCode), String.join (b.map Casino.rankCode),
          name, Casino.render trade, Casino.render balanced, Casino.render full]
        IO.println (String.intercalate "\t" cols)
