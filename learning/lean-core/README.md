# What does a DecisionDSL program prove?

**14 December 2026** · [Executable walkthrough](review.ipynb) · [Basic rules](Rules.lean) · [Missing evidence](Unknowns.lean) · [Axiom audit](Axioms.lean)

A customer receives an item with a zero balance, declines a replacement and requests a refund. Can we explain the request by a desire to restore the missing value? The program can test which actions could serve a goal. The account leaves the effect of the refund request unknown. That missing premise matters even when the recorded action is clear.

The core claim is conditional. **Given a menu, a reading of the evidence and a rule, these actions survive.** Two rules can select different actions from the same menu. Two explanations can select the same action. The observed choice alone cannot identify the rule someone used.

## Read a program in two passes

The [general vocabulary](../../lib/decision-principles/DecisionPrinciples/Foundations/Representation.lean) separates an actor's perspective, purpose and scope (`Frame`), claims with a source and basis (`Claim`), and the chosen action, its later execution and its outcome (`DecisionEpisode`). A given program uses only the types it needs.

The [goal comparison](../../lib/decision-principles/DecisionPrinciples/Evidence.lean#L128) uses a list of actions with a feasibility flag and possible routes, plus a record of stated ends, cues and references. Read its functions in this order. The signatures below omit namespaces and implicit parameters. `α` is the type of an action key.

```lean
-- Generate hypotheses and predict without an answer.
hypotheses : List (OptionModel α) → Evidence → List End
predict    : List (OptionModel α) → End → List α

-- Compare a prediction with an answer and check the evidence.
assess     : List α → α → List α → Fit
credit     : Fit → Bool → Bool → List (Claim String) → Grade
```

The two booleans in `credit` ask whether the prediction narrowed the feasible menu and whether the comparison was complete. [Changing the recorded answer](Rules.lean#L90) in `explain` leaves every goal and predicted list unchanged for fixed inputs. It can change fit and credit. This guarantee starts after coding. It cannot rule out someone using the answer when coding the inputs.

## What counts as an axiom?

A Lean `axiom` declares something without a proof. A `def` specifies how to compute or interpret something. A `theorem` supplies a proof of its statement, which can include explicit hypotheses. A `#guard` checks a particular expression during elaboration.

I checked the declarations of every project module imported by [DecisionPrinciples.V1](../../lib/decision-principles/DecisionPrinciples/V1.lean) with Lean 4.36.0. Both builds declared **zero local axioms**.

| Import of V1 | Project modules | Declarations including generated ones |
| --- | ---: | ---: |
| [Published 1.7.0](../../releases/decision-principles/decision-principles-1.7.0.tar.gz) | 22 | 2,343 |
| [Experimental snapshot](../../releases/decision-principles/experimental-20261214/README.md) used by the current case driver | 30 | 3,930 |

The counts include constructors, generated proofs and other compiler output. They do not measure behavioral coverage. The two imports share the basic rules. The working library also exposes eight experimental modules, including Standards, Priority and Effectiveness. Importing just `DecisionPrinciples` loads Requirement and Allocation.

Across each build, Lean reported only three axiom dependencies. Individual declarations often use fewer.

| Logical axiom | Meaning |
| --- | --- |
| `propext` | Logically equivalent propositions are equal. |
| `Quot.sound` | Related representatives are equal in their quotient. |
| `Classical.choice` | A nonempty type admits a selected element. This logical operation says nothing about a person's preferences. |

For instance, [modus ponens](../../lib/decision-principles/DecisionPrinciples/Foundations/Inference.lean#L4) and `Explanation.predict` use none of the three. The proof of `rivals_violate` uses all three. Given a strict implication `P → Q`, modus ponens infers Q from P and modus tollens infers `¬P` from `¬Q`. Inferring P from Q alone [fails in general](Rules.lean#L10). That invalid converse would turn a match into a claim about a person's motive.

## What does the model take as given?

- **The comparison.** Someone fixes the actor, decision window, distinct alternatives and evidence of access. The ordinary goal comparison in [CaseTrace](../../pages/CaseTrace.lean#L113) treats both actions as feasible. Tests of actual availability, such as [Interaction](../../lib/decision-principles/DecisionPrinciples/Interaction.lean#L130), are separate.
- **The interpretation.** An action has possible means, called routes. A situation cue can suggest an end. A stated end has its own input. The [cue](../../lib/decision-principles/DecisionPrinciples/Evidence.lean#L52) and [route](../../lib/decision-principles/DecisionPrinciples/Evidence.lean#L87) mappings are explicit hypotheses. For example, `breakdown` suggests `function`, and `restore` can serve `function` or `relief`. Execution cannot establish either attribution for a particular person.
- **The policy.** The program specifies whether a consideration is a requirement, a preference, a score or one of several competing reasons. No global axiom requires complete preferences, a single utility function or maximization.

The wider [foundations inventory](../../lib/decision-principles/FOUNDATIONS.md) includes rules for belief revision, uncertainty, bargaining and learning. Importing a rule makes it available. Only a call applies it. For example, [directReasons](../../lib/decision-principles/DecisionPrinciples/Foundations/TheoryGraph.lean#L30) retrieves links between named constructs in a theory. A retrieved correlation cannot establish causation or select an action.

## Basic rules

| Operation | What it does | What can remain unresolved |
| --- | --- | --- |
| [compatibleOptions](../../lib/decision-principles/DecisionPrinciples/PartialChoice.lean) | Remove an action if any criterion is known false. | Unknowns survive. Even the sole survivor can have unknown status. |
| [chooseByRequirement](../../lib/decision-principles/DecisionPrinciples/Requirement.lean) | Select an offered action exactly when it passes and every distinct rival fails. | An unknown rival blocks selection. No selection can also mean zero or several passes. |
| [prioritizeAspects](../../lib/decision-principles/DecisionPrinciples/ChoiceRules.lean) | In the supplied order, keep the matching survivors whenever there are any. Skip an aspect with no matches. | A nonempty menu stays nonempty. Reordering preferences can change the result. |
| [best, satisfice, takeTheBest, tally](../../lib/decision-principles/DecisionPrinciples/Foundations/Choice.lean) | Keep all maxima, take the first acceptable item, follow the first differing cue, or count positive cues. | Scores, thresholds and order require justification. The same cues can support opposite choices under different policies. |
| [Explanation.predict](../../lib/decision-principles/DecisionPrinciples/Evidence.lean#L158) | Compare feasible actions against **one** goal. With complete route lists, keep those offering the goal if any do. | Unknown routes on any feasible action keep all feasible actions. If none offers the goal, all survive as well. |
| [assess](../../lib/decision-principles/DecisionPrinciples/Reconstruction.lean#L13) and [credit](../../lib/decision-principles/DecisionPrinciples/Evidence.lean#L13) | Compare survivors with the recorded action, then check for a grounded, distinguishing reason. | Agreement can receive no credit. A forced action alone supplies no preference evidence. |

### How rules compose

Suppose the only options are to act now or wait. [preservesPrerequisite](../../lib/decision-principles/DecisionPrinciples/Requirement.lean#L51) defines waiting as preserving the prerequisite. Acting now inherits the prerequisite's present status. Apply `chooseByRequirement` to these two assessments. The [result](Rules.lean#L181) is wait exactly when the prerequisite is known to fail now. If it holds, both options preserve it. If it is unknown, acting now is unresolved. This rule alone can never demand immediate action. It makes no commitment to acting later.

The [allocation rules](../../lib/decision-principles/DecisionPrinciples/Allocation.lean) illustrate another composition. When even sharing governs, `evenDivisions 3` offers both (1, 2) and (2, 1). Lean proves conservation and a difference of at most one unit. Favoring a known earlier giver through `returnConcession` can break this tie. The fairness principle and the decision to reciprocate both need justification.

### When do a goal and a requirement agree?

For two distinct feasible actions, the **exact condition** for a goal to keep A alone is

```text
both route lists are known
and at least one route of A serves the goal
and no listed route of B serves the goal
```

[The two-action proof](Rules.lean#L80) generalizes. For **any menu of at least two feasible actions with distinct keys**, make serving the same goal through the same routes the only requirement. Map unknown routes to an unknown assessment. [Lean proves](Rules.lean#L113) that the goal keeps A alone if and only if the requirement selects A.

| Assessment of that goal | Compatible actions | Requirement selects | Goal keeps |
| --- | --- | --- | --- |
| A passes, B fails | A | A | A |
| A passes, B fails, C unknown | A, C | No selection | A, B, C |
| B and D both fail | None | No selection | B, D |
| Only B is offered and it fails | None | No selection | B |

The last row shows why the theorem needs a real alternative. These are tests of the library functions. The forward case driver accepts exactly two actions.

### Does every survivor have a way to win?

Return to the second row. Fill in C's routes however you like. If C serves the goal, A and C survive. Otherwise only A survives. [B drops out under every completion](Unknowns.lean#L151). Yet `predict` returns all three while C is unknown. Here the whole list expresses abstention.

[Motives.possibleWinners](../../lib/decision-principles/DecisionPrinciples/Motives.lean#L114) gives each contender its most favorable values for the unknown tests. Apply it to exactly the same single goal. With a known success it eliminates known failures, leaving A and C. With no known success it [keeps everyone](Unknowns.lean#L58), since every test could fail together.

**The two outputs differ exactly when the menu contains a known success, a known failure and an unknown.** [Proof for arbitrary distinct feasible keys](Unknowns.lean#L86) · [Agreement for two actions](Unknowns.lean#L170). This compares identical single criteria. A different goal, motive or additional priority can change the result for other reasons.

In the [122 case-reader menus](../../lib/decision-principles/studies/interaction/README.md), all 65 three-action menus have complete route lists. Only six menus have missing routes, all with two actions. This inventory cannot test the difference. For a new study with larger menus, decide in advance whether to report abstention or to identify the actions that can survive some completion.

## From a possible explanation to a supported one

The [full reconstruction](../../lib/decision-principles/DecisionPrinciples/Evidence.lean#L155) gathers candidate goals from stated purposes, situation cues and opportunities offered by the actions. It predicts separately for each goal. A [deeper chain](../../lib/decision-principles/DecisionPrinciples/Motives.lean#L48) adds possible motives for a particular route and goal. A later outcome cannot supply a motive clue.

The two-action [forward comparison](../../pages/CaseTrace.lean#L113) tests goals with a coded source basis and eligible motives from separate clues. It keeps each action favored by at least one distinguishing reason. If no reason distinguishes the actions, the result is `open`. Opposing directions give `conflict`. Both return the same two keys. A two-to-one split is still a conflict. The separate [priority rule](../../lib/decision-principles/DecisionPrinciples/Priority.lean#L54) can use an explicit ranking of reasons.

For a valid menu, `assess` distinguishes a unique match, a partial narrowing, a conflict with the observation and an open result. Both an empty prediction and the entire offered menu count as open. An unknown observed key or a prediction outside the menu is invalid. Keep the actual survivor list and the forward state beside the score.

In `explain`, evidence credit requires distinct feasible keys, known route lists, a narrower result containing the observed action, and nonblank source and evidence references for that goal. A stated purpose earns `stated`, a supporting cue earns `context`, and other results earn `unknown`. [Leading goals](../../lib/decision-principles/DecisionPrinciples/Evidence.lean#L174) include all those with stated credit if any exist, otherwise all those with contextual credit. Nonblank references do not verify what the source says or when the actor knew it.

**Answer-change check.** For each of the 122 case-reader menus I ran CaseTrace with each of the two possible answer keys, holding the factors fixed. All 572 full-menu goal predictions stayed identical. At least one goal's fit changed in 99 menus and the list of leading goals changed in 65. The alternate answer is a software control. These counts measure sensitivity to the scoring input and say nothing about predictive accuracy.

## Two examples from the source review

These are retrospective [development cases](../../lib/decision-principles/studies/narrative-review/README.md). The notebook reuses their saved factors and calls CaseTrace. Variations are tests of the software.

- **A31 · Replacement or refund.** A is the replacement, B the refund request. The customer chose B. The source leaves B’s routes unknown. Both survive. Replacing `null` with `[]` asserts a complete empty list. The goal of restoring function would then favor A. Giving B a route to the same goal reopens the comparison.
- **E39 · Message synchronization.** A leaves synchronization running, B disables it. The parent chose B and described protecting another person’s privacy. No precise purpose code was supplied. The route `lowerExposure` generates health and security as candidates. Both single out B in full reconstruction, yet neither earns credit. The forward comparison has no supported goal and remains open.

The first case needs evidence about the rival's means. The second needs a faithful way to represent the stated purpose. Treating both as generic ties would obscure the next research question.

## Replay

Run from the repository root. These commands use the local pinned Lean toolchain and require no model or source corpus.

```sh
(
  cd lib/decision-principles
  lake build
  lake env lean ../../learning/lean-core/Axioms.lean
  lake env lean ../../learning/lean-core/Rules.lean
  lake env lean ../../learning/lean-core/Unknowns.lean
)
```

To check the published version separately, run the following from the repository root.

```sh
review="$PWD/learning/lean-core"
release=decision-principles-1.7.0
work="$(mktemp -d)"
(
  cd releases/decision-principles
  sha256sum --check "$release.tar.gz.sha256" &&
  tar -xzf "$release.tar.gz" -C "$work" &&
  cd "$work/$release" &&
  lake build &&
  lake env lean "$review/Axioms.lean" &&
  lake env lean "$review/Rules.lean" &&
  lake env lean "$review/Unknowns.lean"
)
```

To check the menu counts and the effect of changing only the answer, use the study files in the checkout. The optional third action is a comparison, so the two valid answer keys are A and B.

```sh
PYTHONPATH=pages python3 - <<'PY'
from collections import Counter
from case_runs import cases, run

inputs = [row["request"]["factors"] for row in cases(include_new=True)]
menus = [f["options"] for f in inputs]
counts = Counter((len(m), sum(o["routes"] is None for o in m)) for m in menus)
assert counts == {(2, 0): 51, (2, 1): 4, (2, 2): 2, (3, 0): 65}
print(counts)

def predictions(result):
    return [(r["goal"], r["prediction"]) for r in result["readings"]]

runs = run([dict(factors=f, observed=k) for f in inputs for k in ("A", "B")])
total = fits = leaders = 0
for left, right in zip(runs[::2], runs[1::2], strict=True):
    a, b = left["full"], right["full"]
    assert predictions(a) == predictions(b)
    total += len(a["readings"])
    fits += any(x["fit"] != y["fit"] for x, y in zip(a["readings"], b["readings"]))
    leaders += a["leaders"] != b["leaders"]
assert (total, fits, leaders) == (572, 99, 65)
print(total, fits, leaders)
PY
```
