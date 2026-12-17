import DecisionPrinciples.V1
open DecisionDSL.Priority

/- Independently enumerate strict orders on three reasons, including all
64 directed graphs with no self edges and all eight binary assignments. -/
def permutations3 := [["x","y","z"],["x","z","y"],["y","x","z"],
                      ["y","z","x"],["z","x","y"],["z","y","x"]]

def subsets {α : Type} : List α → List (List α)
  | [] => [[]]
  | a::xs => let rest := subsets xs; rest ++ rest.map (a :: ·)

def agrees (rs : List Reason) (edges : List Edge) : Bool :=
  let orders := permutations3.filter fun order =>
    edges.all fun (x,y) => order.idxOf x < order.idxOf y
  let menu := ["a","b"]
  let expected := menu.filter fun k =>
    orders.any fun order => rs.any fun r => r.supports == k && order.head? == some r.name
  let got := resolve menu rs edges
  got.kept == expected && (got.state == "cycle") == orders.isEmpty

#guard (subsets ["x","y","z"]).all fun left =>
  let rs := ["x","y","z"].map fun n => Reason.mk n (if left.contains n then "a" else "b")
  (subsets [("x","y"),("y","x"),("x","z"),("z","x"),("y","z"),("z","y")]).all (agrees rs)
