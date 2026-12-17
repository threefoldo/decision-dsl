# General-purpose knowledge library

The next goal is to describe what each option lets a person do, what they might value about it and what would change the choice. Build small, reusable rules in Lean. Keep the proposed rules separate from checked ones until new examples support them.

## First deliverable • A fair comparison of ways to meet

**Problem.** The current rule knows that a visit and a call can both provide contact. It cannot infer whether either is available, whether both allow shared activities or whether physical presence matters to this person. A video call incorrectly labeled as physical presence passed two model readings.

**First batch.** Revisit the seven existing contact cases. Preserve the original results. Add a separate comparison for each involving who is present, when, where and what the source actually says. Include the Easter drive (78836), the birthday outing (72276) and a separate case with an unavailable visit (110046). Keep new test accounts separate from these examples.

**First question.** Would the person still travel if the same people could talk remotely? Ask separately whether a call was possible and what could only happen together. A person can prefer being there and still choose video when travel is impossible.

## 1 • Give the library a small vocabulary

**Build.** Represent people, options, timing, availability, action, possible experience and the person who benefits. Each fact has a source, a time and a status such as reported, inferred, hypothetical or unknown. A later reaction stays in the outcome record.

**Lean work.** Reuse the existing option, evidence and motive types. Add a typed way to record how people interact. Keep whether they can meet separate from whether meeting matters. An unknown alternative should remain possible. A rule receives the situation and the menu before the choice is revealed.

**Ready to move on when** examples with both routes available, one unavailable, and an unknown channel all give the expected possibilities. A forced action must provide no preference evidence. Run the five-item circularity check again.

## 2 • Test one rule outside its original story

**Build.** Start with the experimental interaction rule in studies/gaps-100/Modalities.lean. If a person values sharing a place, a feasible in-person option can distinguish otherwise suitable ways to connect. Remove that preference and the advantage should disappear.

**Test.** Freeze the rule. Select new accounts covering family visits, remote work and attending events. Record the source passage or ID, both options and what the actor knew. Have a second reader check the difference before revealing the proposed result. Include cases in which travel is impractical, both options allow meeting, or the person explicitly prefers distance.

**Ready to move on when** the same code works across settings without case IDs, preserves genuine ties and explains the cases where its premise fails. Record every contrary reading. If the opportunity is missing from the data, revise the description first and reserve new cases for testing that revision.

## 3 • Add ordinary benefits and costs in small groups

**Build in order.** Start with time, money, effort and delay. Next add sensory enjoyment, anticipation, relief and rest. Then add giving help, expressing care, privacy and acknowledgment. Finally test ownership, access, flexibility and completing a commitment. Each group should answer a gap seen in reviewed cases.

**Examples.** A walk takes effort, which might be a benefit to someone seeking exercise. Working on a gift could express care, yet an equally welcome purchased gift might serve the same goal. A surprise offer after ordering coffee can change the experience without causing the earlier order.

**Ready to move on when** each rule has an ordinary example, a credible rival, an exception and a missing-information test. Apply it to every option. Check the same benefit on a rival before interpreting any unique result.

## 4 • Combine reasons and test their order

**Keep extraction separate.** [Review the source record](../data_processing/narrative_extraction/README.md) before building NarrativeGraph. Resolve misread evidence at the source. Keep the reviewed facts fixed when changing a reusable premise. A hypothesis may explain a decision but can never correct an observation.

**Reconstruct the whole story.** In [NarrativeGraph v2](narrative-graph-v2/DESIGN.md#what-counts-as-an-interpretation), include the recorded choices and behaviors among the events to explain. Seek one consistent interpretation that connects the facts through reusable Lean rules. Keep assumptions visible and record any gaps. A story can support several interpretations even if we never learn the person's actual motives.

**Decide what transfers.** Keep general inferences in the Lean library, shared premises in world and domain knowledge, and the facts of a particular story in its record. In the [Easter visit](narrative-graph-v2/DESIGN.md#the-easter-visit), the cost of long travel can inform other journeys. The assumption that this writer put family time first stays with this interpretation. Test the shared parts on new stories without carrying over that assumption.

**Run Lean.** Supply the same factors for every option. Use the shared library to check feasibility, derive opportunities, suggest possible motives and compare priority orders. Record the chain from each clue through the rule and intermediate goal to the surviving options. Show rival explanations, ties, forced choices and contradictions. For a separate forward test, withhold the choice, later outcomes and any hypotheses proposed to explain that choice. Only the scorer receives the recorded choice in this test.

**Build.** Connect opportunities to immediate purposes, then to possible deeper motives. Reuse the existing priority comparison to try both orders of conflicting goals. Distinguish a real constraint from a preference. Keep two hypotheses when the evidence cannot rank them.

**Test.** Begin with the 100 recorded decisions as development material. Compare each update against the frozen 1.6 results. Look at changes to individual explanations, especially cases where a previously open choice suddenly looks certain. Track how often an independent clue supports each layer.

**Ready to move on when** any change in the surviving actions can be traced to a named premise and undone by changing that premise alone. A repeated clue still counts once.

## 5 • Grow the library without accumulating guesses

**For every batch.** Use a frozen language model only to translate source information into typed input fields. Keep the observed choice separate. Check each field against the source and mark hypothetical alternatives. Run Lean to generate candidate paths and compare the options. Group repeated ties and contradictions by missing factor. Test proposed library changes on fresh cases, reverse the option order and give rivals the same opportunities. Keep failures visible.

**Admit a rule only after review.** Require a clear meaning, direct evidence for the triggering facts, successful checks in more than one setting, a documented failure boundary and a comparison with the previous version. A rule that duplicates another or succeeds only by omitting a rival benefit stays experimental. Retain older versions for replay.

**Publish the evidence.** For each run record the source keys, split, inputs, frozen model and prompt if used, rule versions, intermediate results, reversals, exceptions and the reason to accept, revise or set aside the candidate. Make the before-and-after example readable on the project pages.

## What to measure after each batch

**Count decisions once.** Report cases with a new distinction supported by evidence, remaining ties, contradictions and conclusions lost when the rival gets the same opportunity. Track separate clues for the goal and the deeper motive. Separate old cases, fresh cases and invented controls.

**Check the cost.** Record review time, model calls, failed outputs and replay time. A cheaper proof is useful even when it explains no additional behavior. Record it as a cost improvement.

**Stop and revise** when a supposed gain comes from a label, a later event, a missing comparison or an assumption that no reviewer can justify. The useful outcome may be a better question rather than a new rule.
