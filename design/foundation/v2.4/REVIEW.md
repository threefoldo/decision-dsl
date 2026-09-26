# Review of Foundation v2.4

2026-09-25 · review of [the adopted snapshot](../../../FOUNDATION-v2.4.md), not a foundation amendment.

Snapshot SHA-256: `dab676d972d7a7557f4de7bbf78e4c86059d124cf7a0c2efd92d25fdbc14bec6`.

**Assessment:** the direction is clear: use existing facts and rules to search for one plausible
reasoning path that reaches an observed choice. The foundation still leaves validity decisions to
the implementer: which combinations are admissible, what a rule must specify, how preferences
constrain a path, and what unsuccessful search establishes. Resolve these before treating a
successful demonstration as evidence that the foundation's acceptance gate works.

This review accepts v2.4's search objective and v2.3's replacement of the earlier build/check
evaluation gate. It does not require recovery of actual human thoughts or a held-out prediction
benchmark. Historical experiments retain their own contracts.

## 1. High priority: “no path exists” requires a bounded, exhausted space

**Location:** snapshot lines 21–32, 45, 118–119, 157–159.

The foundation permits “no path exists” while leaving search bounds and the first rule library
open. A finite library alone does not bound compositions: repetition, nesting and parameter
bindings can still create an unlimited space. The retained
[v2.2 rule-source requirement](../v2.2/RULE-SOURCES.md) explicitly constrained these and distinguished
an exhausted space from an unsuccessful search within a budget. V2.4 should carry that distinction
into its own failure contract.

There also need not be one constraint that blocks every path. One candidate can fail affordability
and another fail seating. Nor does failure prove that a particular fact or rule is missing: the
reported choice and the supplied constraints might simply be incompatible within this space.

**Required clarification:** freeze the admissible facts, rule definitions, bindings and composition
bounds for each run. Facts can be retrieved during search, but their permitted source scope and
eligibility must be declared and their versions recorded. Distinguish:

- a valid path found;
- exhaustive failure within the declared finite space;
- incomplete search because the budget was reached;
- a check that cannot be completed because required information is unavailable.

Report branch-specific blockers or a conflict set. Suggested missing information is a diagnostic
hypothesis, not something established by failure. Search algorithms and numerical budget values
can remain implementation choices.

**Verification example:** stop a search before its final candidate, where the only valid path
exists. The result must be “incomplete,” never “no path exists.”

## 2. High priority: the worked example adds a fact and strengthens a rule

**Location:** snapshot lines 55–62 and 75–80.

“We have two kids” does not establish a four-person household. The example needs that fact as an
explicit illustrative input, or a licensed derivation with sufficient premises.

More substantially, R3 says “running cost matters.” It does not specify that lower running cost
selects the winner among feasible cars, its priority against other reasons, or what happens on a
tie. R1 and R2 leave B and C feasible. Reaching C requires an operation beyond merely recording
that running cost is relevant. An implementation that silently supplies that operation would
create part of the reasoning rule during reconstruction.

**Required clarification:** give library entries executable contracts: required facts, applicability,
operation, result, and missing-value/tie behavior. For this illustration, explicitly supply household
size and an existing rule that prefers the lowest running cost among eligible cars, plus a declared
selection rule. These would be example library inputs, not claims about this person's stated
preferences. If the library lacks the necessary operation, record the gap.

**Verification example:** equalize B's and C's running costs. The path must return a tie or use an
already available tie rule; it must not select C merely because C is the observed answer.

## 3. High priority: a sourced group statistic does not settle personal meaning

**Location:** snapshot lines 47–49, 57–60, 75–76, 92–93 and 158.

The group's typical price can be a supplied fact. Treating it as the reference for this person's
“cheap” is a candidate interpretation licensed by R1. Those are different claims. Search makes
the interpretation traceable, but does not make it an observed personal budget.

Reference-group eligibility is consequently part of validity, not just a later data-selection
detail. Income peers, local buyers and buyers of a particular vehicle class could have different
typical prices. All three statistics might be accurate. Unrestricted group selection could fit the
observed choice without an applicable rule connecting that person to that group.

Likewise, “a more specific fact overrides a general one” is too broad. A person's historical
purchase price and a current group statistic need not describe the same property, time or scope;
neither automatically cancels the other.

**Required clarification:** declare admissible groups and the rules connecting their information to
the person before searching for a matching path. Preserve supplied facts, derived values and
hypothesized meaning bindings as distinct statuses. Permit override only through a declared rule
for comparable claims. Selecting among admissible groups may remain part of the search; a unique
group need not be imposed in advance.

**Verification example:** provide two group statistics and a current explicit personal spending
limit. A candidate must show why its reference group applies and must not bypass the applicable
personal limit to recover the observed choice.

## 4. High priority: hard constraints and preferences have no defined boundary

**Location:** snapshot lines 94–95, 107–112 and 136.

The foundation requires every stated need and limit to be satisfied, but also asks for rules that
combine reasons for and against. It does not say how a soft preference differs from a hard
constraint. “I would rather spend less” and “I cannot spend more than $800” cannot automatically
become the same exclusion test.

If every concern becomes a hard filter, ordinary tradeoffs return no path. If the implementer
decides which concerns to relax while fitting the choice, the library boundary is bypassed.

**Required clarification:** distinguish mandatory requirements, preferences and unresolved
interpretations of a statement. All mandatory requirements must hold. Every stated preference must
remain represented, with any tradeoff governed by an existing applicable rule. A preference can
be outweighed without being omitted. Interpreting a statement as hard or soft must itself have a
source or a permitted interpretation rule.

The emerging teaching sketch already distinguishes `require`, `prefer`, `weigh`, and hard/soft
statements in [its proposed library](../../../learning/notebooks/decision-dsl/search-v2.4/library-everyday-v0.dsl)
and [helper](../../../learning/notebooks/decision-dsl/search-v2.4/search_sketch.py). That is useful
design work, but those distinctions are not yet specified in the adopted foundation. This review
did not execute or evaluate the sketch.

**Verification example:** compare otherwise identical cases with a hard spending cap and a soft
desire to spend less. Only the latter may admit a tradeoff, and only through a supplied rule.

## 5. Medium priority: distinguish the search record from its resulting path

**Location:** snapshot lines 21–22, 87–88, 96–103 and 131–135.

The search legitimately knows the observed choice. The record of hypotheses it tried is useful
reasoning evidence. But it is not clear whether the resulting DSL program executes that search,
executes the discovered decision path, or contains both.

This affects what “reaches the choice” means. A path might select C, leave C tied with B, or merely
fail to exclude C. These are different results. The current gate does not distinguish them.

**Required clarification:** specify two inspectable records, whether or not they share one program:

- the search trace: candidate meanings, bindings and compositions tried, including rejections;
- the admitted reasoning path: dependencies and rule applications from context to its result.

Use the target choice to guide search and check a candidate's output. Do not let it silently supply
a missing tie-break or act as the candidate's conclusion. Declare whether acceptance requires a
selected option or permits membership in a justified set; label those outcomes separately.

**Verification example:** replay a fixed candidate path with the same facts and rules but a
different target label. Its forward result should remain the same; whether it matches the target
changes. This is an execution check, not a new predictive-evaluation requirement.

## 6. Medium priority: narrow the implementation-gap claim to the evidence

**Location:** snapshot lines 123–139.

The archived phone run demonstrates unresolved numeric bindings. It does not by itself establish
the whole list of missing language capabilities. V0.2 already represents scoped decision content,
reasons and attributed policies, and executes declared policies with operation traces. It lacks
the proposed integrated search over meanings and library compositions; its existing traces are
not search traces or automatic revision differences.

Read-only runtime checks in this review used the existing
[phone source](../v2.3/phone-v0.2.dsl), with substitutions supplied in memory to
`racket lib/representation/run.rkt`:

| Inputs | Resolution | Trace operations |
|---|---|---|
| Original unknown price and limit | Unresolved; no option; output exactly matches the archived JSON | `resolve`, `compare` |
| Illustrative price 700, limit 800 | `buy-iphone` | `resolve`, `compare` |
| Illustrative price 900, limit 800 | `buy-other` | `resolve`, `compare` |

The substituted numbers are diagnostic inputs, not estimates or facts about the buyer. These
checks do not show that v0.2 solves vague decisions. They establish the narrower boundary: it can
execute the supplied policy once bindings are available; it does not discover the proposed meaning
and rule combination. The [current grammar](../../../lib/representation/decision-v0.2/GRAMMAR.md)
also documents that boundary under “Policy and resolution.”

**Recommendation:** replace the blanket “None of these exists” with a component-level distinction
between existing representation/execution support and missing search, reason combination and
revision facilities. This avoids redesigning working components on the basis of one unresolved run.

## Minimum contract before implementation

The next foundation revision need not settle a universal grammar. It should settle:

1. What may enter a problem space, including admissible personal preferences and group bindings.
2. What a library rule specifies, and which bounded compositions are permitted.
3. How hard requirements, preferences and uncertain interpretations constrain a path.
4. What the generated program returns, including ties and missing information.
5. What proves a valid path or an exhaustive failure, and what remains incomplete.

Exact arithmetic can stay in Racket while declared DSL operations use it. The car example itself
needs price comparisons; uncertainty concerns the applicable meaning and rules, not the absence
of numeric operations.

Document alignment is also pending: `DESIGN.md` and `EVALUATION.md` still declare v2.2. The v2.4
manifest already records this, so it is an acknowledged follow-up rather than a newly discovered
foundation defect. They should follow the clarified contract before evaluating new work.

## Review evidence and preservation

Reviewed the v2.4 snapshot, rationale and manifest; relevant v2.2/v2.3 rationale; the phone specimen
and archived output; and the v0.2 grammar. Checked the teaching sketch's declarations only where
they clarify an unresolved foundation distinction. All foundation and source-scope hashes in the
v2.4 manifest verified. The three runtime checks above completed successfully.

Only this review document was added. No foundation snapshot, current mirror, grammar, runtime,
notebook, experiment, dataset, archived result or release manifest was changed by this review.
