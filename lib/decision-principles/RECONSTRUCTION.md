# Checklist for reconstructing one decision

Given a situation and an observed choice, explain **why this actor might have chosen this option over the available alternatives**. A good reconstruction answers two questions separately. Does the choice follow from the proposed premises? What evidence connects those premises to this person at the time?

## Checklist

- [ ] **Pin down the choice.** Write one sentence naming the actor, the moment, what they chose, and the live alternatives. Distinguish a request, an intention, an action and its outcome. Mark any alternatives supplied by the analyst. If the menu is incomplete, limit the comparison to the named alternatives.
- [ ] **Identify the evidence for each premise.** Give the source passage or record ID. Mark each premise as an observation, the actor's stated reason, an analyst assumption, or unknown. Specify whose belief it was and when the evidence became available. A later account can report an earlier motive. A later benefit alone cannot establish that the actor anticipated it.
- [ ] **Look for the motive behind the stated reason.** Start with the situation before the decision. Ask what the actor wanted to feel, change, restore, or avoid. Trace how the stated activity could serve that goal. Use everyday knowledge to generate other ways of serving it. Mark these as analyst-generated unless the actor actually considered them. Allow the stated reason to be an immediate purpose, a partial account, or a possible pretext. Calling it a pretext adds a claim about the speaker's intent that needs its own evidence.
- [ ] **State the contrast in ordinary language.** Complete “Choosing A over B would help the actor ___ because ___.” Identify the difference between the options that matters for that purpose. Distinguish a strict requirement from a preference. If the record gives the action alone, say what difference you would need to know.
- [ ] **Choose the simplest applicable library rule.** Name the exact v1 Lean declaration and explain why its inputs fit the case. Use `DecisionDSL.MoodRepair.pathways` for possible routes from everyday activities to valued experiences, `DecisionDSL.chooseByRequirement` for a binding requirement, `DecisionDSL.Basic.takeTheBest` for ordered cues, or `DecisionDSL.compatibleOptions` when the evidence can only eliminate possibilities. Justify cue order, thresholds, scores and tie handling independently of the choice, or expose them as assumptions. [Rule guide](FOUNDATIONS.md)
- [ ] **Run the reasoning forward.** Set aside the answer label while binding the inputs. Apply the same criteria to every live option. Record each intermediate value or surviving set and which premise produced it. Write the case as data and the conclusion as a call to the public library. For example, pass resources, proposed goals and candidate plans directly to `DecisionDSL.MeansEnd.pursue`. Show which rule output feeds the next rule. When a step needs a new inference, state it in domain-independent terms, test it with a rival premise, and put it in the library before using it in a case. Check the conclusion in Lean with `import DecisionPrinciples.V1`. Compare it with the observed choice only after the run. If the choice was visible throughout, identify the analysis as retrospective.
- [ ] **Challenge the explanation.** Hold everything else fixed and remove, reverse or mark unknown the premise doing the most work. Record how the conclusion changes. Try a plausible rival explanation if the evidence admits one. If two rules explain the same choice, name an observation that would distinguish them. If the only justification for a decisive input is “they chose A,” remove that input and rerun.
- [ ] **State exactly what follows.** Record the result as a unique choice, several compatible choices, an unresolved choice, or a contradiction with the record. Then state how well the *reason* is grounded. A unique Lean result can depend on an unverified motive. An actor can also state a genuine reason that explains only part of their decision. Retain mismatches and name the smallest missing fact that would matter.

### Verify the library against the decision

First show the source, then the exact program with only the information eligible at the decision time. Run the existing rules and freeze the predictions before scoring. Keep the action reported in conversation separate from any later record of the transaction. See the [binary verification workflow](studies/verification-v1/README.md).

A unique mismatch calls for an investigation. Check the target, timing, speaker and alternative first. If the program lost a source fact, test a versioned input correction under the same rules. If an inference is at fault, hold the program fixed and test a rule change. Start domain assumptions in the relevant study. Check shared principles against fresh cases in multiple domains. If identical inputs have opposite records, look for a missing distinction or preserve the uncertainty.

### Infer from a known decision

For unresolved comparisons, call `DecisionDSL.Reconstruction.Gaps.discover` before supplying the observed choice to `Gaps.check`. Keep contrary results. Check whether a rival could share the benefit that made an explanation look unique. If that change restores the tie, ask what evidence establishes the difference. [Case ledger and method](studies/gaps-100/README.md)

For a deeper explanation, use `DecisionDSL.Reconstruction.Motives.reconstruct`. Trace an action through its immediate objective to a possible motive. Record whether both levels use the same clue. Test the broad motive, then constrain it with `throughEnds`. Reverse competing priorities, add a plausible substitute and retain conflicts. A motive can explain why the person wanted something without establishing why they chose this particular action. [Worked examples](studies/motives-100/README.md)

In v1.4, use `DecisionDSL.Reconstruction.Explanation.explain` for a coded situation and a menu of possible means. For the earlier plan API, check `Reading.grade` as well as fit. An unsupported end can fit perfectly. Add a third action that could serve the same purpose and report exactly which options the evidence can still distinguish. [Study and examples](studies/reconstruction-100/README.md)

Use `DecisionDSL.Reconstruction.reconstruct` with the available resources, a menu of plans, separately attributed evidence, and the observed choice. It generates candidate goals before comparing any prediction to the observation. Inspect the surviving alternatives, the fit, and whether the goal distinguishes feasible plans. Keep rival readings and ask what evidence would distinguish them. For other library mechanisms, such as discounting or reciprocity, pass their forward results to `DecisionDSL.Reconstruction.assess`. A tie or an uninformative fit is a substantive result. [Examples across the studies](studies/EXAMPLES.md)

## What to show for each run

| Field | Record |
|---|---|
| Problem | Source ID and decision question |
| Program | Situation factors, options and source references, without the answer |
| Evidence | Stated goals, earlier cues, assumptions, unknowns and later outcomes kept separate |
| Rules | Shared Lean declarations and the arguments supplied |
| Trace | Intermediate goals, possible motives, priority orders and surviving options |
| Challenge | One changed premise and its effect on the result |
| Comparison | Separate recorded choice, fit, unresolved alternatives and replay command |
| Mismatch review | Disputed premise or rule, source location, proposed check and effect on other cases |

## Two applications

**HappyDB 29865.** A bad workday was followed by more bad news on the radio. The writer then decided to treat themself to coffee. Together these details support a mood-repair motive: find a small, pleasant change in how the evening feels. Talking with someone, watching a movie, eating something enjoyable, and browsing a shop are possible ways to pursue that goal. Only the coffee stop and the two routes are in the writer's account. Everyday mood-regulation research supports considering a repertoire of pleasurable or social activities. Whether a specific activity appeals to this person remains a case premise. [Thayer, Newman and McClain](https://pubmed.ncbi.nlm.nih.gov/7983582/) · [Examples of everyday strategies](https://pmc.ncbi.nlm.nih.gov/articles/PMC3740499/)

Both routes offered coffee. Going inside could make choosing a doughnut part of the treat: looking at the display and anticipating something good can itself be enjoyable. The writer supplied the immediate reason about freshness; linking browsing to pleasure is an inference. Staff conversation was another opportunity, including potentially at the window. The account records no such conversation. The Lean comparison leaves the route open on social contact alone when both routes offer it. A rival interpretation is purely practical: the writer cared about selecting a fresh doughnut. Asking whether they would still have gone inside if freshness were guaranteed at the window would help separate these readings. [Executable motive and route comparisons](studies/cross-dataset-v1/CoffeeMood.lean)

At checkout a coworker unexpectedly offered to pay. The writer found him attractive, thanked him, felt their face redden, and said they would see him the next day. Pleasure, excitement or self-consciousness are plausible readings of that reaction and can coexist. The encounter helps explain why the episode was worth recounting as a happy moment. It happened after the order; the earlier appeal of being around people requires no expectation of meeting this particular coworker. [Case evidence](studies/cross-dataset-v1/01-evidence.md) · [Original HappyDB record 29865](https://github.com/megagonlabs/HappyDB/blob/b9e529e1e639db96871b6fa3250bf8664ba1ff85/happydb/data/original_hm.csv)

**HappyDB 33484.** A parent reported that their daughter came to them for homework help rather than asking the other parent. The record supplies the choice and an alternative. It gives no comparison of availability or expertise. The library leaves the decision open when both eligibility inputs are unknown. Filling in “the chosen parent was better at homework” from the choice itself would make the explanation circular. The daughter's account of what mattered, or evidence of whom she believed available, could distinguish candidate explanations. [Source account](studies/cross-dataset-v1/01-evidence.md) · [Lean check for the unresolved choice](studies/cross-dataset-v1/Cases.lean)
