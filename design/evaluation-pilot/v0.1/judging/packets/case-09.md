# case-09

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P441.txt

Source location: Baron 4e, printed pp.490–491 (PDF 506–507); source/TD-P441.txt
Source question: None

## Meaning items to mark
- m1 (concept): A personal rule covering a class of similar future occasions.
- m2 (relation): The person expects one violation to predict violations on similar occasions (a belief, not a certainty).
- m3 (rule): Seeing the class rather than the single case can make moderation win.
- m4 (qualification): Three responses to violation: exceptions weaken the rule; self-punishment (esp. when rules are too strict) can cause cycles; otherwise defeat of self-control.
- m5 (qualification): Proposed account attributed to Ainslie; not a clinical protocol.

## Must not be added
- a deterministic relapse rule
- a clinical protocol
- a claim that rules always work

## Translation X

1. **Situation**

A single decision, "fourth-beer," concerns an entity called "drinker" considering a fourth beer tonight. Two times are defined: "tonight" and "similar future evenings." A "drink-rule" is defined as a plan with unspecified (?) content and no described means. The basis attributes this to a mechanism described in Baron pp.490-491, citing "Ainslie's account," but explicitly not this person's actual choice.

2. **Question or decision**

The decision offers two closed alternatives, "indulge" and "abstain," both with unspecified (?) answer content.

3. **Reasoning**

Three context items are reported, none evaluated toward a resolution since no policy is declared: the drinker intends the (unspecified) drink-rule for similar future evenings; the drinker expects some relation, under an unstated condition, between an unspecified state "at tonight" and an unspecified state "at similar-nights"; and the drinker anticipates guilt, with an unspecified eliciting target, tied to the fourth-beer decision itself.

4. **Conclusions**

Query "result" (resolve fourth-beer) returns "unresolved," reason "No source-grounded resolver is supplied," consistent with the decision's explicit unknown policy. Query "stated-context" returns the three context items exactly as declared (intends, expects, emotion), with no further computation performed on them.

5. **Qualifications**

All three context items are attributed to the drinker as reported content, not verified facts. The guilt is explicitly "anticipated," not "felt" — a projected state. The policy is explicitly marked unknown, with its basis stating plainly that the cited source describes a general mechanism (Ainslie's account), not this particular person's choice.

6. **Could not interpret**

The content of drink-rule (what the personal rule actually says) is left an unspecified plan (?) with no means. The two "at" clauses inside the expectation context, and the eliciting target of the anticipated guilt, are all left as explicit unknowns (?) by the program — not omissions in this reading, but blanks in the source program itself.


## Translation Y

1. **Situation.** A single decision, subject "s1," names one person entity (n3). Two time points are defined (n4, n5). A largely unspecified plan (n6, with no stated means) is defined. The decision offers a closed choice between two options (n7, n8), both with unspecified content.

2. **Question or decision.** No resolver is supplied (policy "unknown"); the file records surrounding context for an otherwise-undecided choice, without ever deciding it.

3. **Reasoning.** Three contexts are attached: the person intends the (unspecified) plan, targeting the second time point; the person expects an unspecified condition at that second time to be qualified by an unspecified condition at the first time; and the person is attributed an anticipated feeling of guilt whose eliciting target is unstated but whose decision target is this same decision.

4. **Conclusions.** Resolving the decision returns "unresolved," reason "No source-grounded resolver is supplied," consistent with its "unknown" policy. The contexts query echoes back the three attributed statements (intends, expects, emotion) exactly as declared, with no further computation performed.

5. **Qualifications.** All three contexts are reported mental-state attributions about the person — an intention, an expectation, and an anticipated emotion — not facts about what will happen or what was chosen. The emotion is explicitly "anticipated," not felt, and several of its arguments (the eliciting target, the plan's means, the conditions at both times) are left unknown ("?") rather than asserted.

6. **Could not interpret.** The decision's subject, the two option contents, what the intended plan and its target time actually involve, and what conditions the person expects at the two named times are all opaque; the case appears designed around a situation where most substantive detail was simply not captured, leaving guilt, intention, and expectation as the only recorded texture.

