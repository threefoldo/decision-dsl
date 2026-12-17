# DecisionDSL case workflow

The decision-translate skill converts a supplied case into data. Additional project skills can be created as needed. Within a case run, the model’s role is limited to translation. Replays start with saved inputs. Lean computes all candidate goals, motive paths, priority comparisons and checks against the recorded choice.

| Step | Implementation | Output |
|---|---|---|
| Translate a new source when needed | [decision-translate](../.claude/skills/decision-translate/SKILL.md) | Typed factors and evidence references |
| Load or validate input | [case_runs.py](../pages/case_runs.py) | Factors and a separately supplied observed key |
| Execute shared rules | [CaseTrace.lean](../pages/CaseTrace.lean) | JSON predictions, paths, ties and conflicts |
| Extract source observations | [narrative-extract](../.claude/skills/narrative-extract/SKILL.md), [source review](../data_processing/narrative_extraction/README.md), [visit record](../data_processing/narrative_extraction/visit-v1/records/HappyDB-78836.json) and [checks](../data_processing/narrative_extraction/test_review.py) | Prepare a separate versioned record with reporter, actor, options, time and exact evidence. Review all source changes upstream. |
| Build NarrativeGraph from a reviewed record | [Adapter](../lib/decision-principles/studies/narrative-graph-v2-2/assemble.py) and [handoff tests](../lib/decision-principles/studies/narrative-graph-v2-2/test_assemble.py) | Reject missing approval, changed claims and event discrepancies. Preserve the record under every scenario. |
| Run an executable interpretation (v2.2) | [Programs](../lib/decision-principles/studies/narrative-graph-v2-2/README.md), [Lean checks](../lib/decision-principles/studies/narrative-graph-v2-2/Check.lean), [replay](../lib/decision-principles/studies/narrative-graph-v2-2/replay.py) and [knowledge tests](../lib/decision-principles/studies/narrative-graph-v2-2/knowledge.py) | Compare effects and costs, fit a stable scoped order and run it again without the answer. Test knowledge changes separately. |
| Reconstruct one decision (v2) | [Rules](../lib/decision-principles/DecisionPrinciples/V2/Rules.lean), [NarrativeGraph](../lib/decision-principles/DecisionPrinciples/V2/NarrativeGraph.lean), [runner](../lib/decision-principles/studies/narrative-graph-v2/Run.lean), [evaluation](../lib/decision-principles/studies/narrative-graph-v2/evaluate.py) and [tests](../lib/decision-principles/studies/narrative-graph-v2/test_v2.py) | Apply the 18 shared rules and 22 knowledge entries, expose hypotheses and distinguish earlier reasons from later events. |
| Audit a whole story and test reuse (v2.1) | [Study](../lib/decision-principles/studies/narrative-graph-v2-1/README.md), [replay](../lib/decision-principles/studies/narrative-graph-v2-1/replay.py), [case display](../lib/decision-principles/studies/narrative-graph-v2-1/show.py), [offline reader](../pages/narrativegraph.py), [proofs](../lib/decision-principles/studies/narrative-graph-v2-1/Check.lean) and [regression tests](../lib/decision-principles/studies/narrative-graph-v2-1/test_scale.py) | Compare the source inventory with event traces, unused facts, rival decisions, translation differences and knowledge removals. |
| Publish the case pages | [build_pages.py](../pages/build_pages.py) and [research.py](../pages/research.py) | Problem, inputs, rules, results and replay |
| Verify | [test_pages.py](../pages/test_pages.py) | Translation checks, comparison with saved runs, changed-answer controls and page tests |

## Why some historical files remain

- The [ratings pilot](../learning/lean-pilot/checks/replay.py) verifies the hashes of the original pilot and Wake scripts. It imports the [deterministic search baseline](../.claude/skills/decision-rule-stage/scripts/search.py) at its original path. Its [tests](../.claude/skills/decision-rule-stage/scripts/test_search.py) still exercise that baseline. There is no runnable agent skill in that directory.
- The [gap study](../lib/decision-principles/studies/gaps-100/pins.rb) verifies the exact option encoder in its input manifest. Its offline replay reads saved responses. None of these scripts is a dependency of the case driver.
- The two independent model readers are preserved in the [1.6.0 release](../releases/decision-principles/decision-principles-1.6.0.tar.gz). The original seven-step and two-loop workflows, including the old workers and checks, are recoverable from Git revision `0d5be88`. Historical notebooks keep their frozen input snapshots.

Ratchet management commands are shared Console infrastructure. They have no role in decision inference.
