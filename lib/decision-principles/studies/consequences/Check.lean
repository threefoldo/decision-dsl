import DecisionPrinciples.V1
open DecisionDSL DecisionDSL.Effectiveness DecisionDSL.Consequences

private def p : Problem := ⟨[⟨"a",some true⟩,⟨"b",some false⟩],⟨[],none,none⟩,[.progress],[]⟩
private def xs : List Reading := [(⟨"a",.progress⟩,.planYes),(⟨"b",.progress⟩,.planNo)]
private def t : Test := ⟨.progress,.resourceAvailable,.performance⟩
private def path := (derive t.start t.target 4).getD []
#guard path.map (·.requires) == [.resourceUsedWell,.practiceSuffices,.preparationTransfers]
#guard derive .resourceAvailable .performance 2 == none
#guard derive .contact .prepared 4 == none
#guard (derive .resourceAvailable .futureOpportunity 4).map List.length == some 4
#guard (analyze p xs {t with target := .resourceAvailable}).toOption.isNone
#guard (analyze p xs {t with goal := .care}).toOption.isNone
#guard (analyze p (xs ++ xs) t).toOption.isNone
#guard (analyze p xs t).toOption.any fun r =>
  r.direct.robust == ["a"] && r.broken.all (fun x => x.2.exclusive == []) &&
  r.routeOnly.exclusive == ["a"] && r.full.exclusive == ["a","b"] && r.full.robust == []

/-- Independent exhaustive check of the shortest sufficient sets. -/
private def partials : List Premise → List Assignment
  | [] => [[]]
  | x::rest =>
    let tail := partials rest
    tail ++ tail.map ((x,true) :: ·) ++ tail.map ((x,false) :: ·)

private def agrees (menu : List String) (vs : List Premise) (ws : List Scenario) : Bool :=
  menu.all fun k =>
    let good := (partials vs).filter fun subset =>
      let compatible := ws.filter fun w => subset.all w.inputs.contains
      !compatible.isEmpty && compatible.all fun w => w.world.result.kept == [k]
    let shortest := good.filter fun a => some a.length == (good.map List.length).min?
    let actual := certificates k ws vs
    actual.length == shortest.length && shortest.all actual.contains

#guard
  let vs := unknowns xs path ["a","b"]
  let ws := (assignments vs).map fun a =>
    Scenario.mk a (compareEffects p (propagate .progress xs path a))
  ws.length == 32 && agrees ["a","b"] vs ws
