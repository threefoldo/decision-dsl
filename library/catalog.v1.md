# DecisionDSL case workflow

The decision-translate skill converts a supplied case into data. Additional project skills can be created as needed. Within a case run, the model’s role is limited to translation. Replays start with saved inputs. Lean computes all candidate goals, motive paths, priority comparisons and checks against the recorded choice.

| Step | Implementation | Output |
|---|---|---|
| Translate a new source when needed | [decision-translate](../.claude/skills/decision-translate/SKILL.md) | Typed factors and evidence references |
| Load or validate input | [case_runs.py](../pages/case_runs.py) | Factors and a separately supplied observed key |
| Execute shared rules | [CaseTrace.lean](../pages/CaseTrace.lean) | JSON predictions, paths, ties and conflicts |
| Publish the case pages | [build_pages.py](../pages/build_pages.py) and [research.py](../pages/research.py) | Problem, inputs, rules, results and replay |
| Verify | [test_pages.py](../pages/test_pages.py) | Translation checks, comparison with saved runs, changed-answer controls and page tests |

## Why some historical files remain

- The [ratings pilot](../learning/lean-pilot/checks/replay.py) verifies the hashes of the original pilot and Wake scripts. It imports the [deterministic search baseline](../.claude/skills/decision-rule-stage/scripts/search.py) at its original path. Its [tests](../.claude/skills/decision-rule-stage/scripts/test_search.py) still exercise that baseline. There is no runnable agent skill in that directory.
- The [gap study](../lib/decision-principles/studies/gaps-100/pins.rb) verifies the exact option encoder in its input manifest. Its offline replay reads saved responses. None of these scripts is a dependency of the case driver.
- The two independent model readers are preserved in the [1.6.0 release](../releases/decision-principles/decision-principles-1.6.0.tar.gz). The original seven-step and two-loop workflows, including the old workers and checks, are recoverable from Git revision `0d5be88`. Historical notebooks keep their frozen input snapshots.

Ratchet management commands are shared Console infrastructure. They have no role in decision inference.
