import DecisionPrinciples.V1

open DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Motives

private def contribute : OptionModel Nat := ⟨1, some [.assistance], true⟩
private def retain : OptionModel Nat := ⟨2, some [.reserve], true⟩
private def both := [contribute, retain]
private def noPressure : Pressure Nat := ⟨"", fun _ => none⟩

#guard suggests .sourceDoubt == [.reliability]
#guard predict both .reliability == [1,2]
#guard suggests .recipientNeed == [.care]
#guard predict both .care == [1]
#guard predict [retain,contribute] .care == [1]
#guard predict [contribute,{retain with routes := some [.reserve,.assistance]}] .care == [1,2]
#guard predict [{contribute with routes := none},retain] .care == [1,2]
#guard suggestsMotive .limitedFunds == [.financialResilience]
#guard (comparePriorities both .financialResilience noPressure).motiveOnly == [2]
#guard (comparePriorities [{contribute with routes := some [.assistance,.reserve]},retain]
   .financialResilience noPressure).motiveOnly == [1,2]
#guard assess [1,2] 1 [2] == .conflicts
#guard assess [1,2] 2 [2] == .singlesOut
