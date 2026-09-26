# Decision DSL: reasoning with estimates under uncertainty

**Foundation version: 2.3 — adopted September 25, 2026.**
Supersedes [v2.2](FOUNDATION-v2.2.md) for new work. It keeps the task of [v2.0](FOUNDATION-v2.0.md)
(work backward from a decision's context and its choice to an executable program) and v2.2's rule
that rules are selected from a library, never invented. It fixes the scope and the central
operation. The earlier snapshots are unchanged. The implementation remains
DSL v0.2, which does not yet support what this foundation requires (§6).

## 1. Scope: uncertainty, not calculation

**If a problem can be stated exactly in numbers, write it in Racket.** No DSL is needed.

Examples are expected accuracy of two diagnostic tests, or a weighted score with given weights. The
alternatives, criteria and trade-offs are all given, so the answer follows by calculation, and a
general programming language already represents both the problem and its solution.

**The DSL is for decisions stated with uncertainty and vague terms.** For example:

> I like iPhone because it's safe, but I don't want to spend too much on a phone.

- **"Safe"** is the person's judgment, not a measured property.
- **"Too much"** has no stated amount.
- **The trade-off** between safety and cost is not given.

Most real decisions are like this. Several choices are reasonable and none is provably best. A
general program can store these words, but it cannot say what they mean, how to fill in what is
missing, or how the conclusion changes when something is learned. That is the DSL's job.

## 2. The task

Given a decision's context and the person's choice, write a DSL program that reaches the choice
by combining three kinds of element:

| Element | Where it comes from | Example |
|---|---|---|
| **Facts** | Stated in the context, attributed to whoever stated them | She believes the iPhone is safe; she does not want to spend too much |
| **Rules** | An existing library of reasoning rules (the three books, common decision heuristics) | A spending limit rules out an option, unless a stronger stated reason overrides it |
| **Estimates** | Values a vague term needs but nobody stated, filled in by common sense | "Too much" for a phone ≈ above a typical phone price |

The program **may not invent facts or rules**. It **may estimate**: that is the main task of
reasoning. A program that reaches the choice through a valid combination of facts, rules and
estimates is a good answer. It is one reasonable way to reach that choice, not a claim about the
person's actual thoughts.

## 3. Estimates: guess, then correct

When a rule needs a value that the context does not supply, the program estimates it:

1. **Best available source first:**
   - a fact about this person;
   - then something else in the context;
   - then common sense, such as a typical phone price.
2. **Every estimate records:**
   - its value, or a range;
   - its source;
   - its status, *estimated*, which is kept separate from *stated*.
3. **Estimates are made before looking at the choice.** An estimate changed so that the program
   reaches the choice is labeled *fitted to the choice*. It is allowed, but counted.
4. **A later fact replaces an estimate.** The program runs again, and its trace shows which
   conclusions changed.

Estimates give the choice check its force. A common-sense estimate is fixed without looking at the
choice, so the program can fail to reach it. When it fails, one of three things follows:
- a stronger rule is needed;
- a fact is missing;
- the estimate must be fitted, and is counted as such.

Each of these is information.

## 4. Worked example

The context is the sentence above, and **she bought the iPhone.** The dollar amounts below are
illustrative common-sense estimates, not checked market figures.

| Step | Element | Status |
|---|---|---|
| 1 | She believes the iPhone is safe; this is her reason *for* it | Fact (stated) |
| 2 | She does not want to spend too much; this is a reason *against* expensive phones | Fact (stated) |
| 3 | iPhone price ≈ \$1,000 | Estimate (common sense: current iPhone models) |
| 4 | "Too much" ≈ above a typical phone price, ≈ \$700 | Estimate (common sense) |
| 5 | \$1,000 > \$700, so the cost reason applies against the iPhone | Rule: compare the price with the limit |
| 6 | Both reasons apply. A rule is needed to decide between them. | Rule from the library, or none |

**Without a combining rule, the program does not reach the iPhone.** Two valid continuations exist:
- **Rule:** "a reason the person states as what they like can outweigh a soft limit, 'too much'."
  With it, the program reaches the iPhone. The combination is facts 1–2, estimates 3–4 and that
  rule, and it is a good answer.
- **Correction by a fact:** later she says, "my last phone cost \$1,100". The fact replaces
  estimate 4, and "too much" is now above about \$1,100. The cost reason no longer applies, and
  the program reaches the iPhone without the combining rule. The trace shows the change at step 5.

If she had bought a cheaper phone instead, estimates 3–5 reach it directly, with the rule "a
spending limit overrides a liking". The same facts and estimates support either choice with
different rules. So the answer check alone does not decide quality; §5 does.

## 5. What makes one answer better than another

The gate comes first: the program reaches the choice through facts, library rules and estimates
only. Among programs that pass, quality is judged by:

1. **Facts used:** more of what the person said is used, and none is silently dropped.
2. **Estimates:** each has a stated source, and common sense is preferred over fitting to the
   choice. Fewer estimates fitted to the choice is better. Estimates must be plausible for this
   person and context.
3. **Rules:** existing library rules, applied to the kind of fact they are about. Rules that
   ignore every difference between the options (for example "go with your gut") do not count
   as reaching the choice.
4. **Correctability:** when a fact replaces an estimate, the program reruns and the change is
   traced to the steps that used the estimate.

When the context later supplies more facts about the person, a better program needs fewer
corrections: its estimates were closer.

## 6. What the language needs

DSL v0.2 was run on the example sentence on 2026-09-25. It can:
- keep "she believes the iPhone is safe" as her belief;
- keep that belief as a reason for the iPhone, and the wish to limit spending as a reason against.

It cannot yet:
- **Estimate:** "too much" can only be written as an unknown number, which stops every comparison.
  The language needs an *estimate* form with value or range, source and status, and an operation
  that replaces it with a fact.
- **Combine reasons:** its rules test only comparisons and equality; they cannot weigh a reason for
  against a reason against.
- **Revise:** there is no way to replace a value with a later fact and trace the effect.

These three are the first language work under this foundation. The
[evaluation pilot](design/evaluation-pilot/v0.1/PILOT-REPORT.md) found related gaps: a group cannot
choose, a policy must end in a choice, and assumptions live only in strings.

## 7. Material and boundaries

- **Material:** decisions with vague or uncertain content and a known choice, such as stated reasons
  with a purchase, Psych-101 transcripts where instructions leave room for interpretation, or book
  cases whose account is qualitative. Exact numerical problems from the books belong to Racket.
- **The literature (`local-literature-v1`):** it supplies the rule library and the common-sense
  basis of estimates. Its inventories (v0.6) are a source of rules and cases, not a coverage
  target.
- **Pinning:** foundation, source scope, data and DSL versions are pinned separately.
- **Earlier work:** v2.3 does not change DSL v0.2, R01, the chapter probes, the evaluation pilot,
  protocol v1.0, or their verdicts.
- **Still open:**
  - which common-sense sources are acceptable for estimates, and how to record them;
  - the first rule library for combining reasons;
  - the first case set.

See the [change rationale](design/foundation/v2.3/CHANGES.md) and the
[version register](design/foundation/README.md).
