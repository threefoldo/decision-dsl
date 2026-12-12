import DecisionPrinciples.V1
open DecisionDSL DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation

private def items : List (MeansEnd.Plan String) :=
  ["a","b","c","d","e"].map fun name => {action := name, features := [.includesItem name]}

-- For every possible choice, one spurious winner in raw v1.3 fit, none after grading.
#guard items.all fun item =>
  let readings := reconstruct [] items [] item.action
  (readings.filter (·.fit == .singlesOut)).length == 1 &&
  readings.all (fun r => r.grade true == .unknown)

#guard (reconstruct [] items [(.enjoyItem "a", [⟨"likes a", .hypothesis, "guess"⟩])] "a").all
  (fun r => r.grade true == .unknown)
#guard (reconstruct [] items [(.enjoyItem "a", [⟨"prior favorite", .observation, "diary"⟩])] "a").any
  (fun r => r.grade true == .context && r.grade false == .unknown)

private def protect : OptionModel Nat := ⟨1, some [.reserve], true⟩
private def spend : OptionModel Nat := ⟨2, some [.indulge], true⟩
private def reason : Evidence := ⟨"report","set aside for emergencies",[],[.security]⟩
#guard leading (explain [protect,spend] reason 1) == [.security]
#guard leading (explain [protect,spend] reason 2) == []
#guard leading (explain [protect,spend] reason 3) == []
#guard leading (explain [protect,{spend with feasible := false}] reason 1) == []
#guard leading (explain [protect,{spend with routes := none}] reason 1) == []
#guard leading (explain [protect,{spend with routes := some [.withdrawal]}] reason 1) == []
#guard leading (explain [protect,spend] {reason with source := ""} 1) == []
#guard leading (explain [protect,spend] {reason with stated := [.security,.autonomy]} 1) ==
  [.security,.autonomy]
#guard leading (explain [protect,spend] {reason with cues := [.priorAim]} 1) == [.security]
#guard leading (explain [protect,spend] {reason with stated := [], cues := [.priorAim]} 1) ==
  [.progress]

-- A preference match can explain a particular gift even if both express care.
private def gift : OptionModel Nat := ⟨1, some [.tailoredOffer], true⟩
private def genericGift : OptionModel Nat := ⟨2, some [.assistance], true⟩
private def taste : Evidence := ⟨"report","known favorite",[.recipientTaste],[]⟩
#guard leading (explain [gift,genericGift] taste 1) == [.tailoring]
#guard leading (explain [gift,{genericGift with routes := gift.routes}] taste 1) == []
#guard leading (explain [gift,genericGift] {taste with cues := [.recipientNeed]} 1) == []
