# NarrativeGraph development cases

Each section covers one actor and decision window. Source links point to the paraphrase and menu. The [original queue](queue.psv) and [stress queue](stress/queue.psv) identify the originals by digest. Open the [event ranges](events.psv) or [stress ranges](stress/events.psv) to check an occurrence. `Conditional` includes the use of a proposed menu. `Generic` means a conjecture with no evidence credit.

From the repository root run `python3 lib/decision-principles/studies/narrative-graph-v2-1/show.py H100011.1` with any ID below. Add `--json` for all inputs, steps, candidates and replay checks. The [study](README.md) defines the measures.

## Primary pilot

### H111194.1

[HappyDB source](stories.psv#L2) · granddaughter · The next few days

**Problem statement**<br>
She had been out frequently. Her grandparent wanted her nearby. She announced plans to stay home. Whether she stayed is unknown.

**What accounts for this behavior?**<br>
A — Go out<br>
B — Stay home<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(granddaughter)`, `detail(granddaughter, frequent_outings)`, `detail(granddaughter, grandparent_wants_proximity)`, `initial_plan(granddaughter, B)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
none

**Interpretation 1** · unscored · open events

Hypotheses · none

- `initial_plan(granddaughter, B)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(granddaughter, frequent_outings)`, `detail(granddaughter, grandparent_wants_proximity)`, `initial_plan(granddaughter, B)`

Candidate replay matched the graph, steps and coverage.

### H76525.1

[HappyDB source](stories.psv#L3) · coworker · Initial work commitment

**Problem statement**<br>
The person had been expected to perform some work. The person cancelled.

**What accounts for this behavior?**<br>
A — Cancel the commitment<br>
B — Keep the original arrangement<br>
B is a proposed contrast.

**Later**<br>
The writer expected to have to fill in.

**Before the decision**<br>
`actor(coworker)`, `detail(coworker, work_commitment)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(coworker, A)`, `later_outcome(coworker, coverage_expected)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(coworker, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(coworker, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(coworker, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(coworker, A)` · generic · unopposed · roots pro_reason(coworker, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(coworker, coverage_expected)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(coworker, work_commitment)`, `actual_action(coworker, A)`, `later_outcome(coworker, coverage_expected)`

Candidate replay matched the graph, steps and coverage.

### H76525.2

[HappyDB source](stories.psv#L4) · coworker · After cancelling

**Problem statement**<br>
The person had cancelled and the writer expected to fill in. The person came after all and did the work. No change of mind was stated.

**What accounts for this behavior?**<br>
A — Turn up and do the work<br>
B — Stay away<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(coworker)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(coworker, prior_cancellation)`, `detail(coworker, replacement_expected)`, `instance_of(A, task_execution)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(coworker, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(coworker, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(coworker, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(coworker, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(coworker, A)` · generic · unopposed · roots pro_reason(coworker, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(coworker, prior_cancellation)`, `detail(coworker, replacement_expected)`, `instance_of(A, task_execution)`, `actual_action(coworker, A)`

Candidate replay matched the graph, steps and coverage.

### H89290.1

[HappyDB source](stories.psv#L5) · writer · Playoff game

**Problem statement**<br>
The writer usually enjoys sports to a degree. This was a playoff game. The writer attended a basketball playoff.

**What accounts for this behavior?**<br>
A — Attend the game<br>
B — Skip the game<br>
B is a proposed contrast.

**Later**<br>
They enjoyed the crowd and atmosphere.

**Before the decision**<br>
`actor(writer)`, `detail(writer, usual_enjoyment)`, `detail(writer, playoff_game)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
actual_action(writer, A) + pro_reason(writer, A, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, usual_enjoyment)`, `detail(writer, playoff_game)`, `actual_action(writer, A)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H74875.1

[HappyDB source](stories.psv#L6) · writer · Home purchase

**Problem statement**<br>
No reason for buying was supplied. The writer bought a house.

**What accounts for this behavior?**<br>
A — Defer buying<br>
B — Buy a house<br>
A is a proposed contrast.

**Later**<br>
An inspection followed.

**Before the decision**<br>
`actor(writer)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### H74875.2

[HappyDB source](stories.psv#L7) · household · Home inspection

**Problem statement**<br>
They had bought a home and the writer was worried about problems. They arranged to have it inspected.

**What accounts for this behavior?**<br>
A — Arrange an inspection<br>
B — Skip inspection<br>
B is a proposed contrast.

**Later**<br>
No major problems surfaced. The writer was pleased.

**Before the decision**<br>
`actor(household)`, `detail(household, house_purchased)`, `detail(household, inspection_worry)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(household, A)`, `later_outcome(household, clear_inspection)`, `later_outcome(household, writer_pleased)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(household, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(household, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(household, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(household, A)` · generic · unopposed · roots pro_reason(household, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(household, clear_inspection)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(household, writer_pleased)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(household, house_purchased)`, `detail(household, inspection_worry)`, `actual_action(household, A)`, `later_outcome(household, clear_inspection)`, `later_outcome(household, writer_pleased)`

Candidate replay matched the graph, steps and coverage.

### H104308.1

[HappyDB source](stories.psv#L8) · husband · Preparing for a second vehicle

**Problem statement**<br>
The family is expecting a child. Their vehicle search is going poorly. The husband wants a family vehicle in time. He is selling items.

**What accounts for this behavior?**<br>
A — Keep the items<br>
B — Sell household items<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(husband)`, `detail(husband, child_expected)`, `detail(husband, search_difficult)`, `has_goal(husband, task_completion)`, `instance_of(B, task_execution)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(husband, B)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(B) + instance_of(B, task_execution) + promotes(task_execution, task_completion) → promotes(B, task_completion) [u_category_promotes]
option(B) + has_goal(husband, task_completion) + promotes(B, task_completion) → pro_reason(husband, B, task_completion) [u_goal_promotes]
```

- `actual_action(husband, B)` · conditional · unopposed · roots pro_reason(husband, B, task_completion) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(husband, child_expected)`, `detail(husband, search_difficult)`

Candidate replay matched the graph, steps and coverage.

### H104308.2

[HappyDB source](stories.psv#L9) · husband · Finding a family car

**Problem statement**<br>
They need a second vehicle before the baby arrives and the search is difficult. He is exploring more affordable ways of getting a car.

**What accounts for this behavior?**<br>
A — Look for a cheaper car<br>
B — Continue the same search<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(husband)`, `detail(husband, vehicle_needed_before_birth)`, `detail(husband, search_difficult)`, `has_goal(husband, task_completion)`, `instance_of(A, task_execution)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(husband, A)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(A) + has_goal(husband, task_completion) + promotes(A, task_completion) → pro_reason(husband, A, task_completion) [u_goal_promotes]
```

- `actual_action(husband, A)` · conditional · unopposed · roots pro_reason(husband, A, task_completion) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(husband, vehicle_needed_before_birth)`, `detail(husband, search_difficult)`

Candidate replay matched the graph, steps and coverage.

### H83774.1

[HappyDB source](stories.psv#L10) · father · Replacing a broken car

**Problem statement**<br>
The writer's previous car broke down and they were unsure what to do. The father bought a car for the writer.

**What accounts for this behavior?**<br>
A — Do not buy a replacement<br>
B — Buy a replacement for the writer<br>
A is a proposed contrast.

**Later**<br>
The writer welcomed the solution.

**Before the decision**<br>
`actor(father)`, `detail(father, recipient_car_failed)`, `instance_of(B, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(father, B)`, `later_outcome(father, recipient_pleased)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(father, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, altruistic_support) + promotes(altruistic_support, help_others) → promotes(B, help_others) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(father, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(father, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(father, B)` · generic · unopposed · roots pro_reason(father, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(father, recipient_pleased)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(father, recipient_car_failed)`, `instance_of(B, altruistic_support)`, `actual_action(father, B)`, `later_outcome(father, recipient_pleased)`

Candidate replay matched the graph, steps and coverage.

### H90562.1

[HappyDB source](stories.psv#L11) · household · Timing of a new pet

**Problem statement**<br>
Their previous dog died at Christmas. They had learned of a pregnancy alongside the poor prognosis and the writer still missed the dog. They waited until the week of Valentine's Day.

**What accounts for this behavior?**<br>
A — Get another dog immediately<br>
B — Wait to get a dog<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(household)`, `detail(household, pet_loss)`, `detail(household, pregnancy_news)`, `detail(household, missing_pet)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(household, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(household, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(household, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(household, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(household, B)` · generic · unopposed · roots pro_reason(household, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(household, pet_loss)`, `detail(household, pregnancy_news)`, `detail(household, missing_pet)`, `actual_action(household, B)`

Candidate replay matched the graph, steps and coverage.

### H90562.2

[HappyDB source](stories.psv#L12) · writer · After waiting for a pet

**Problem statement**<br>
The writer missed the previous dog and wanted a dog to cuddle. The writer got another dog.

**What accounts for this behavior?**<br>
A — Get another dog<br>
B — Keep waiting<br>
Both alternatives appear in the account.

**Later**<br>
They described strong affection for the new dog.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, previous_wait)`, `detail(writer, desired_companionship)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
actual_action(writer, A) + pro_reason(writer, A, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, previous_wait)`, `detail(writer, desired_companionship)`, `actual_action(writer, A)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H44129.1

[HappyDB source](stories.psv#L13) · family · School transfer

**Problem statement**<br>
A move and a school change for the children had been planned. At the last minute the family decided to stay.

**What accounts for this behavior?**<br>
A — Move<br>
B — Stay where they were<br>
Both alternatives appear in the account.

**Later**<br>
The children remained at school. The writer was happy about their welcome.

**Before the decision**<br>
`actor(family)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(family, school_change_expected)`, `initial_plan(family, A)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`changed_mind(family, A, B)`, `actual_action(family, B)`, `later_outcome(family, same_school)`, `later_feeling(family, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(family, personal_fulfillment)`, `instance_of(B, valued_activity)`, `salience_shift(family, personal_fulfillment)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(family, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(family, B, personal_fulfillment) [u_goal_promotes]
initial_plan(family, A) + changed_mind(family, A, B) + pro_reason(family, B, personal_fulfillment) + salience_shift(family, personal_fulfillment) → explains(changed_mind, B, personal_fulfillment) [u_connect_reversal]
actual_action(family, B) + pro_reason(family, B, personal_fulfillment) + later_feeling(family, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `initial_plan(family, A)` · unresolved · noLink · roots none · unanswered opposition none
- `changed_mind(family, A, B)` · generic · rule · roots explains(changed_mind, B, personal_fulfillment) · unanswered opposition none
- `actual_action(family, B)` · generic · unopposed · roots pro_reason(family, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(family, same_school)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(family, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(family, school_change_expected)`, `initial_plan(family, A)`, `changed_mind(family, A, B)`, `actual_action(family, B)`, `later_outcome(family, same_school)`, `later_feeling(family, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H44129.2

[HappyDB source](stories.psv#L14) · classmates · School welcome

**Problem statement**<br>
The children had been expected to leave but came back to class. Classmates rushed to hug them.

**What accounts for this behavior?**<br>
A — Give a routine greeting<br>
B — Run up to hug the children<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(classmates)`, `detail(classmates, children_returned)`, `detail(classmates, departure_expected)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(classmates, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(classmates, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(classmates, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(classmates, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(classmates, B)` · generic · unopposed · roots pro_reason(classmates, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(classmates, children_returned)`, `detail(classmates, departure_expected)`, `actual_action(classmates, B)`

Candidate replay matched the graph, steps and coverage.

### H36719.1

[HappyDB source](stories.psv#L15) · wife · Earlier gift

**Problem statement**<br>
The two shared a religious connection. Its timing relative to the gift is unclear. The wife gave the hairdresser a Bible years earlier.

**What accounts for this behavior?**<br>
A — Give the hairdresser a Bible<br>
B — Do not give the book<br>
B is a proposed contrast.

**Later**<br>
The hairdresser filled the margins with notes.

**Before the decision**<br>
`actor(wife)`, `detail(wife, religious_connection_timing_uncertain)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(wife, A)`, `later_outcome(wife, margins_filled)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(wife, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(wife, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(wife, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(wife, A)` · generic · unopposed · roots pro_reason(wife, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(wife, margins_filled)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(wife, religious_connection_timing_uncertain)`, `actual_action(wife, A)`, `later_outcome(wife, margins_filled)`

Candidate replay matched the graph, steps and coverage.

### H36719.2

[HappyDB source](stories.psv#L16) · hairdresser · Replacing the annotated book

**Problem statement**<br>
The margins of the gift were full of notes. She got another Bible.

**What accounts for this behavior?**<br>
A — Continue with the old copy alone<br>
B — Get another copy<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(hairdresser)`, `detail(hairdresser, no_margin_space)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(hairdresser, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(hairdresser, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(hairdresser, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(hairdresser, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(hairdresser, B)` · generic · unopposed · roots pro_reason(hairdresser, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(hairdresser, no_margin_space)`, `actual_action(hairdresser, B)`

Candidate replay matched the graph, steps and coverage.

### H36719.3

[HappyDB source](stories.psv#L17) · hairdresser · Keeping the first copy

**Problem statement**<br>
She had received a Bible as a gift and annotated it heavily. She had obtained a replacement. She put the first book on display for visitors to see.

**What accounts for this behavior?**<br>
A — Display the first copy at home<br>
B — Put the first copy away<br>
B is a proposed contrast.

**Later**<br>
She told the giver at an appointment.

**Before the decision**<br>
`actor(hairdresser)`, `detail(hairdresser, annotated_book)`, `detail(hairdresser, replacement_acquired)`, `detail(hairdresser, display_for_visitors)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(hairdresser, A)`, `later_outcome(hairdresser, giver_informed)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(hairdresser, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(hairdresser, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(hairdresser, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(hairdresser, A)` · generic · unopposed · roots pro_reason(hairdresser, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(hairdresser, giver_informed)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(hairdresser, annotated_book)`, `detail(hairdresser, replacement_acquired)`, `detail(hairdresser, display_for_visitors)`, `actual_action(hairdresser, A)`, `later_outcome(hairdresser, giver_informed)`

Candidate replay matched the graph, steps and coverage.

### H68322.1

[HappyDB source](stories.psv#L18) · writer · School reunion

**Problem statement**<br>
The writer and a close school friend lost touch for twelve years. The writer met the old friend.

**What accounts for this behavior?**<br>
A — Meet the friend<br>
B — Remain out of touch<br>
Both alternatives appear in the account.

**Later**<br>
The reunion made the writer very happy.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, former_close_friend)`, `detail(writer, lost_contact)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
actual_action(writer, A) + pro_reason(writer, A, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, former_close_friend)`, `detail(writer, lost_contact)`, `instance_of(A, direct_contact_channel)`, `actual_action(writer, A)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H82493.1

[HappyDB source](stories.psv#L19) · mother_in_law · Clothing for a wedding

**Problem statement**<br>
The writer could not afford a dress for a family wedding. The relative set out to find clothing for it. The mother-in-law took the writer shopping.

**What accounts for this behavior?**<br>
A — Take the writer dress shopping<br>
B — Leave shopping to the writer<br>
B is a proposed contrast.

**Later**<br>
They anticipated another trip. A purchase is unreported.

**Before the decision**<br>
`actor(mother_in_law)`, `detail(mother_in_law, wedding)`, `detail(mother_in_law, recipient_could_not_afford_dress)`, `has_goal(mother_in_law, task_completion)`, `instance_of(A, task_execution)`, `instance_of(A, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(mother_in_law, A)`, `later_outcome(mother_in_law, another_trip_expected)`

**Interpretation 1** · conditional · open events

Hypotheses · none

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(A) + instance_of(A, altruistic_support) + promotes(altruistic_support, help_others) → promotes(A, help_others) [u_category_promotes]
option(A) + has_goal(mother_in_law, task_completion) + promotes(A, task_completion) → pro_reason(mother_in_law, A, task_completion) [u_goal_promotes]
```

- `actual_action(mother_in_law, A)` · conditional · unopposed · roots pro_reason(mother_in_law, A, task_completion) · unanswered opposition none
- `later_outcome(mother_in_law, another_trip_expected)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(mother_in_law, wedding)`, `detail(mother_in_law, recipient_could_not_afford_dress)`, `instance_of(A, altruistic_support)`, `later_outcome(mother_in_law, another_trip_expected)`

Candidate replay matched the graph, steps and coverage.

### H100696.1

[HappyDB source](stories.psv#L20) · writer · Relocating

**Problem statement**<br>
The writer wanted to move across the country and could not do so while the house remained unsold. The writer sold the house.

**What accounts for this behavior?**<br>
A — Sell the house<br>
B — Keep the house<br>
B is a proposed contrast.

**Later**<br>
Whether they moved is unknown.

**Before the decision**<br>
`actor(writer)`, `detail(writer, sale_required_to_relocate)`, `has_goal(writer, task_completion)`, `instance_of(A, task_execution)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(A) + has_goal(writer, task_completion) + promotes(A, task_completion) → pro_reason(writer, A, task_completion) [u_goal_promotes]
```

- `actual_action(writer, A)` · conditional · unopposed · roots pro_reason(writer, A, task_completion) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, sale_required_to_relocate)`

Candidate replay matched the graph, steps and coverage.

### H59033.1

[HappyDB source](stories.psv#L21) · writer · Sharing casting news

**Problem statement**<br>
On the fourth audition the writer landed a first acting role in Los Angeles. They were surprised and excited on receiving the news. The writer called their mother and sisters right away.

**What accounts for this behavior?**<br>
A — Wait to tell family<br>
B — Call family immediately<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, role_announced)`, `detail(writer, excited)`, `detail(writer, fourth_audition)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, role_announced)`, `detail(writer, excited)`, `detail(writer, fourth_audition)`, `instance_of(B, direct_contact_channel)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### H100011.1

[HappyDB source](stories.psv#L22) · son · Tires for a parent

**Problem statement**<br>
The son had a new tire-store job. He stated a safety goal for the parent and announced his plan. He carried out the purchase.

**What accounts for this behavior?**<br>
A — Buy four new tires for the parent<br>
B — Do not buy tires<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(son)`, `detail(son, tire_store_job)`, `has_goal(son, safety)`, `instance_of(A, altruistic_support)`, `initial_plan(son, A)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `instance_of(A, safe_action)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(son, A)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(A) + instance_of(A, altruistic_support) + promotes(altruistic_support, help_others) → promotes(A, help_others) [u_category_promotes]
option(A) + instance_of(A, safe_action) + promotes(safe_action, safety) → promotes(A, safety) [u_category_promotes]
option(A) + has_goal(son, safety) + promotes(A, safety) → pro_reason(son, A, safety) [u_goal_promotes]
initial_plan(son, A) + pro_reason(son, A, safety) → explains(initial_plan, A, safety) [u_connect_initial_plan]
```

- `initial_plan(son, A)` · conditional · rule · roots explains(initial_plan, A, safety) · unanswered opposition none
- `actual_action(son, A)` · conditional · unopposed · roots pro_reason(son, A, safety) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(son, tire_store_job)`, `instance_of(A, altruistic_support)`

Candidate replay matched the graph, steps and coverage.

### H88020.1

[HappyDB source](stories.psv#L23) · nephew · Hunting report

**Problem statement**<br>
The nephew had done well while hunting. The nephew described his success to the writer.

**What accounts for this behavior?**<br>
A — Tell the writer about the hunt<br>
B — Keep the result private<br>
B is a proposed contrast.

**Later**<br>
The writer was happy to hear it.

**Before the decision**<br>
`actor(nephew)`, `detail(nephew, hunting_success)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(nephew, A)`, `later_outcome(nephew, listener_pleased)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(nephew, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(nephew, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(nephew, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(nephew, A)` · generic · unopposed · roots pro_reason(nephew, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(nephew, listener_pleased)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(nephew, hunting_success)`, `instance_of(A, direct_contact_channel)`, `actual_action(nephew, A)`, `later_outcome(nephew, listener_pleased)`

Candidate replay matched the graph, steps and coverage.

### H78071.1

[HappyDB source](stories.psv#L24) · daughter · Talking about meals

**Problem statement**<br>
She enjoys time with her father and especially his food. She told him that she preferred eating with him over other places.

**What accounts for this behavior?**<br>
A — Tell her father about her preference<br>
B — Keep the preference private<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(daughter)`, `detail(daughter, enjoys_meals)`, `detail(daughter, prefers_fathers_cooking)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(daughter, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(daughter, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(daughter, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(daughter, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(daughter, A)` · generic · unopposed · roots pro_reason(daughter, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(daughter, enjoys_meals)`, `detail(daughter, prefers_fathers_cooking)`, `instance_of(A, direct_contact_channel)`, `actual_action(daughter, A)`

Candidate replay matched the graph, steps and coverage.

### H47199.1

[HappyDB source](stories.psv#L25) · son · Homework request

**Problem statement**<br>
The son was doing homework. He asked for help.

**What accounts for this behavior?**<br>
A — Ask the parent for help<br>
B — Continue without asking the parent<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(son)`, `detail(son, homework)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(son, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(son, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(son, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(son, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(son, A)` · generic · unopposed · roots pro_reason(son, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(son, homework)`, `instance_of(A, direct_contact_channel)`, `actual_action(son, A)`

Candidate replay matched the graph, steps and coverage.

### H47199.2

[HappyDB source](stories.psv#L26) · parent · Homework explanation

**Problem statement**<br>
The son asked the parent for help with homework. The parent explained the material.

**What accounts for this behavior?**<br>
A — Leave it to the teacher<br>
B — Explain the work to the son<br>
A is a proposed contrast.

**Later**<br>
The son reported a clearer explanation and improved understanding.

**Before the decision**<br>
`actor(parent)`, `detail(parent, child_requested_help)`, `instance_of(B, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(parent, B)`, `later_outcome(parent, son_understood)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(parent, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, altruistic_support) + promotes(altruistic_support, help_others) → promotes(B, help_others) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(parent, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(parent, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(parent, B)` · generic · unopposed · roots pro_reason(parent, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(parent, son_understood)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(parent, child_requested_help)`, `instance_of(B, altruistic_support)`, `actual_action(parent, B)`, `later_outcome(parent, son_understood)`

Candidate replay matched the graph, steps and coverage.

### H43326.1

[HappyDB source](stories.psv#L27) · friend · Gift for the writer

**Problem statement**<br>
The writer had been feeling low. Whether the friend knew this beforehand is unclear. The friend mailed a gift that morning.

**What accounts for this behavior?**<br>
A — Do not mail a gift<br>
B — Mail a gift<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(friend)`, `detail(friend, recipient_low_mood_knowledge_unknown)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(friend, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(friend, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(friend, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, B)` · generic · unopposed · roots pro_reason(friend, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, recipient_low_mood_knowledge_unknown)`, `actual_action(friend, B)`

Candidate replay matched the graph, steps and coverage.

### H43326.2

[HappyDB source](stories.psv#L28) · friend · Talking about the gift

**Problem statement**<br>
The friends were talking and a gift was already in the mail. The friend disclosed the gift.

**What accounts for this behavior?**<br>
A — Leave it a surprise<br>
B — Mention the mailed gift<br>
A is a proposed contrast.

**Later**<br>
The writer was happy and anticipated the next day's mail.

**Before the decision**<br>
`actor(friend)`, `detail(friend, gift_mailed)`, `detail(friend, friends_talking)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(friend, B)`, `later_outcome(friend, recipient_pleased)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(friend, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(friend, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, B)` · generic · unopposed · roots pro_reason(friend, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(friend, recipient_pleased)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, gift_mailed)`, `detail(friend, friends_talking)`, `instance_of(B, direct_contact_channel)`, `actual_action(friend, B)`, `later_outcome(friend, recipient_pleased)`

Candidate replay matched the graph, steps and coverage.

### H119599.1

[HappyDB source](stories.psv#L29) · boss · Feedback at work

**Problem statement**<br>
The boss described the writer as exceeding expectations and addressing problems promptly. The boss told the writer that the work was appreciated.

**What accounts for this behavior?**<br>
A — Praise the writer directly<br>
B — Withhold feedback<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(boss)`, `detail(boss, above_expectations)`, `detail(boss, quick_corrections)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(boss, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(boss, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(boss, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(boss, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(boss, A)` · generic · unopposed · roots pro_reason(boss, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(boss, above_expectations)`, `detail(boss, quick_corrections)`, `instance_of(A, direct_contact_channel)`, `actual_action(boss, A)`

Candidate replay matched the graph, steps and coverage.

### H92916.1

[HappyDB source](stories.psv#L30) · niece · Saying goodbye

**Problem statement**<br>
The young niece was about to go home. The niece hugged the writer and said she loved them.

**What accounts for this behavior?**<br>
A — Hug the writer and express affection<br>
B — Leave without the farewell<br>
B is a proposed contrast.

**Later**<br>
She went home.

**Before the decision**<br>
`actor(niece)`, `detail(niece, imminent_departure)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(niece, A)`, `later_outcome(niece, went_home)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(niece, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(niece, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(niece, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(niece, A)` · generic · unopposed · roots pro_reason(niece, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(niece, went_home)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(niece, imminent_departure)`, `instance_of(A, direct_contact_channel)`, `actual_action(niece, A)`, `later_outcome(niece, went_home)`

Candidate replay matched the graph, steps and coverage.

### H31623.1

[HappyDB source](stories.psv#L31) · grandmother · Health update

**Problem statement**<br>
The grandmother's illness was improving. She phoned the writer about the improvement.

**What accounts for this behavior?**<br>
A — Wait to share the news<br>
B — Call with the news<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(grandmother)`, `detail(grandmother, health_improving)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(grandmother, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(grandmother, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(grandmother, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(grandmother, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(grandmother, B)` · generic · unopposed · roots pro_reason(grandmother, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(grandmother, health_improving)`, `instance_of(B, direct_contact_channel)`, `actual_action(grandmother, B)`

Candidate replay matched the graph, steps and coverage.

### H108246.1

[HappyDB source](stories.psv#L32) · customer · Food order

**Problem statement**<br>
The writer was ordering a meal at a restaurant. The writer ordered a medium meal.

**What accounts for this behavior?**<br>
A — Order a medium meal<br>
B — Choose another order size<br>
B is a proposed contrast.

**Later**<br>
The worker noticed the customer staring.

**Before the decision**<br>
`actor(customer)`, `detail(customer, ordering_meal)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(customer, A)`, `later_outcome(customer, awkward_encounter)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(customer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(customer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(customer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(customer, A)` · generic · unopposed · roots pro_reason(customer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(customer, awkward_encounter)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(customer, ordering_meal)`, `actual_action(customer, A)`, `later_outcome(customer, awkward_encounter)`

Candidate replay matched the graph, steps and coverage.

### H108246.2

[HappyDB source](stories.psv#L33) · worker · Serving the order

**Problem statement**<br>
An awkward encounter had occurred while the customer waited. The worker personally brought the meal and mentioned extra fries for the wait.

**What accounts for this behavior?**<br>
A — Call the order number<br>
B — Deliver the meal to the table<br>
Both alternatives appear in the account.

**Later**<br>
The customer did not consider the wait excessive.

**Before the decision**<br>
`actor(worker)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(worker, waiting_customer)`, `detail(worker, awkward_encounter)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(worker, fries_attributed_to_wait)`, `actual_action(worker, B)`, `later_outcome(worker, customer_assessment)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(worker, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(worker, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(worker, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(worker, B)` · generic · unopposed · roots pro_reason(worker, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(worker, customer_assessment)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(worker, waiting_customer)`, `detail(worker, awkward_encounter)`, `at_decision(worker, fries_attributed_to_wait)`, `actual_action(worker, B)`, `later_outcome(worker, customer_assessment)`

Candidate replay matched the graph, steps and coverage.

### H44836.1

[HappyDB source](stories.psv#L34) · husband · Listening to a spouse

**Problem statement**<br>
The writer had been trying to discuss the husband's treatment of others and preoccupation with people who were absent. The writer reported that the husband listened.

**What accounts for this behavior?**<br>
A — Listen to the writer<br>
B — Continue reminiscing<br>
Both alternatives appear in the account.

**Later**<br>
The writer perceived renewed appreciation for people present.

**Before the decision**<br>
`actor(husband)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(husband, prior_discussion)`, `detail(husband, focus_on_absent_people)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(husband, A)`, `later_outcome(husband, perceived_appreciation)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(husband, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(husband, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(husband, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(husband, A)` · generic · unopposed · roots pro_reason(husband, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(husband, perceived_appreciation)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(husband, prior_discussion)`, `detail(husband, focus_on_absent_people)`, `actual_action(husband, A)`, `later_outcome(husband, perceived_appreciation)`

Candidate replay matched the graph, steps and coverage.

### H98628.1

[HappyDB source](stories.psv#L35) · writer · Caring for succulents

**Problem statement**<br>
The writer had been learning about succulent care over several years and had never seen a cactus bloom. The writer maintained a growing collection.

**What accounts for this behavior?**<br>
A — Stop expanding the garden<br>
B — Continue cultivating the garden<br>
A is a proposed contrast.

**Later**<br>
Two cacti flowered and the writer was excited.

**Before the decision**<br>
`actor(writer)`, `detail(writer, learning_plant_care)`, `detail(writer, no_previous_blooms)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, cacti_flowered)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actual_action(writer, B) + pro_reason(writer, B, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, cacti_flowered)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, learning_plant_care)`, `detail(writer, no_previous_blooms)`, `actual_action(writer, B)`, `later_outcome(writer, cacti_flowered)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H66796.1

[HappyDB source](stories.psv#L36) · son · Touching the dog

**Problem statement**<br>
The family dog was present. The son stroked the dog gently.

**What accounts for this behavior?**<br>
A — Hit or pull the dog's fur<br>
B — Pat the dog gently<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(son)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(son, family_dog)`

**Context**<br>
`instance_of(A, unsafe_action)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(son, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(son, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(A) + instance_of(A, unsafe_action) + harms(unsafe_action, safety) → harms(A, safety) [u_category_harms]
option(B) + has_goal(son, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(son, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(son, B)` · generic · unopposed · roots pro_reason(son, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(son, family_dog)`, `actual_action(son, B)`

Candidate replay matched the graph, steps and coverage.

### H71681.1

[HappyDB source](stories.psv#L37) · household · Water service

**Problem statement**<br>
The household faced loss of water service over an outstanding bill. The household managed to pay.

**What accounts for this behavior?**<br>
A — Leave the bill unpaid<br>
B — Pay the bill<br>
A is a proposed contrast.

**Later**<br>
Shutoff was avoided.

**Before the decision**<br>
`actor(household)`, `detail(household, outstanding_bill)`, `detail(household, risk_of_shutoff)`, `instance_of(B, task_execution)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(household, B)`, `later_outcome(household, service_continued)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(household, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, task_execution) + promotes(task_execution, task_completion) → promotes(B, task_completion) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(household, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(household, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(household, B)` · generic · unopposed · roots pro_reason(household, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(household, service_continued)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(household, outstanding_bill)`, `detail(household, risk_of_shutoff)`, `instance_of(B, task_execution)`, `actual_action(household, B)`, `later_outcome(household, service_continued)`

Candidate replay matched the graph, steps and coverage.

### H55153.1

[HappyDB source](stories.psv#L38) · packer · Packing a shipment

**Problem statement**<br>
A supply order needed protective packaging. One shipment used bubble wrap.

**What accounts for this behavior?**<br>
A — Use bubble wrap<br>
B — Use air pillows<br>
Both alternatives appear in the account.

**Later**<br>
The writer saw the packaging on opening the supplies.

**Before the decision**<br>
`actor(packer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(packer, protective_packing)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(packer, A)`, `later_outcome(packer, package_opened)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(packer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(packer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(packer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(packer, A)` · generic · unopposed · roots pro_reason(packer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(packer, package_opened)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(packer, protective_packing)`, `actual_action(packer, A)`, `later_outcome(packer, package_opened)`

Candidate replay matched the graph, steps and coverage.

### H74920.1

[HappyDB source](stories.psv#L39) · platform · Comment reactions

**Problem statement**<br>
Previously users could only like comments. The platform implemented emoji reactions.

**What accounts for this behavior?**<br>
A — Add emoji reactions<br>
B — Keep the earlier response only<br>
Both alternatives appear in the account.

**Later**<br>
The writer discovered the change while browsing.

**Before the decision**<br>
`actor(platform)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(platform, previous_like_only)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(platform, A)`, `later_outcome(platform, user_discovery)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(platform, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(platform, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(platform, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(platform, A)` · generic · unopposed · roots pro_reason(platform, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(platform, user_discovery)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(platform, previous_like_only)`, `actual_action(platform, A)`, `later_outcome(platform, user_discovery)`

Candidate replay matched the graph, steps and coverage.

### H88564.1

[HappyDB source](stories.psv#L40) · repairer · Tire repair

**Problem statement**<br>
A tire needed repair. The person performing it was unnamed. The tire was treated with canned material.

**What accounts for this behavior?**<br>
A — Use a repair service<br>
B — Use canned repair material<br>
Both alternatives appear in the account.

**Later**<br>
The repair succeeded.

**Before the decision**<br>
`actor(repairer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(repairer, needed_repair)`, `instance_of(A, task_execution)`, `instance_of(B, task_execution)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(repairer, B)`, `later_outcome(repairer, tire_fixed)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(repairer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(B) + instance_of(B, task_execution) + promotes(task_execution, task_completion) → promotes(B, task_completion) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(repairer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(repairer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(repairer, B)` · generic · unopposed · roots pro_reason(repairer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(repairer, tire_fixed)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(repairer, needed_repair)`, `instance_of(A, task_execution)`, `instance_of(B, task_execution)`, `actual_action(repairer, B)`, `later_outcome(repairer, tire_fixed)`

Candidate replay matched the graph, steps and coverage.

### H35621.1

[HappyDB source](stories.psv#L41) · writer · Driving a different car

**Problem statement**<br>
The driver had used an older car. The driver used a new car.

**What accounts for this behavior?**<br>
A — Drive the old car<br>
B — Drive the new car<br>
Both alternatives appear in the account.

**Later**<br>
They noticed a difference.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, older_car)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, difference_noticed)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, difference_noticed)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, older_car)`, `actual_action(writer, B)`, `later_outcome(writer, difference_noticed)`

Candidate replay matched the graph, steps and coverage.

### H72284.1

[HappyDB source](stories.psv#L42) · writer · Securing medicine

**Problem statement**<br>
The writer needed medicine to sleep. A medical appointment was two months away and the supply was nearly gone. Running out risked an emergency visit. The writer obtained the medicine.

**What accounts for this behavior?**<br>
A — Wait for the appointment<br>
B — Obtain the medicine<br>
A is a proposed contrast.

**Later**<br>
Whether sleep improved is unknown.

**Before the decision**<br>
`actor(writer)`, `detail(writer, medicine_needed_for_sleep)`, `detail(writer, appointment_delay)`, `detail(writer, low_supply)`, `detail(writer, emergency_risk)`, `has_goal(writer, health_wellbeing)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, medicine_needed_for_sleep)`, `detail(writer, appointment_delay)`, `detail(writer, low_supply)`, `detail(writer, emergency_risk)`, `has_goal(writer, health_wellbeing)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### H115686.1

[HappyDB source](stories.psv#L43) · writer · Voting by mail

**Problem statement**<br>
The writer wanted to vote by mail in an upcoming election. The writer registered for an absentee ballot.

**What accounts for this behavior?**<br>
A — Register for an absentee ballot<br>
B — Do not register for that ballot<br>
B is a proposed contrast.

**Later**<br>
Casting a vote is unreported.

**Before the decision**<br>
`actor(writer)`, `detail(writer, mail_vote)`, `has_goal(writer, task_completion)`, `instance_of(A, task_execution)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(A) + has_goal(writer, task_completion) + promotes(A, task_completion) → pro_reason(writer, A, task_completion) [u_goal_promotes]
```

- `actual_action(writer, A)` · conditional · unopposed · roots pro_reason(writer, A, task_completion) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, mail_vote)`

Candidate replay matched the graph, steps and coverage.

### H75468.1

[HappyDB source](stories.psv#L44) · writer · Streaming movies

**Problem statement**<br>
The writer wanted to stream films to a television. The writer bought the device.

**What accounts for this behavior?**<br>
A — Forego the purchase<br>
B — Buy a streaming device<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, streaming_purpose)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, streaming_purpose)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### H107716.1

[HappyDB source](stories.psv#L45) · writer · Watching a program

**Problem statement**<br>
The writer wanted to see a particular series featuring a favorite actor. The writer got the channel.

**What accounts for this behavior?**<br>
A — Get the channel<br>
B — Skip the channel<br>
B is a proposed contrast.

**Later**<br>
They were happy about getting it.

**Before the decision**<br>
`actor(writer)`, `detail(writer, viewing_purpose)`, `detail(writer, favorite_actor)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
actual_action(writer, A) + pro_reason(writer, A, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, viewing_purpose)`, `detail(writer, favorite_actor)`, `actual_action(writer, A)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H76455.1

[HappyDB source](stories.psv#L46) · writer · Cleaning supplies

**Problem statement**<br>
The writer wanted to begin cleaning a newly acquired item. The writer had ordered the supplies.

**What accounts for this behavior?**<br>
A — Defer ordering<br>
B — Order cleaning materials<br>
A is a proposed contrast.

**Later**<br>
The supplies arrived. Completion of cleaning is unknown.

**Before the decision**<br>
`actor(writer)`, `detail(writer, cleaning_purpose)`, `has_goal(writer, task_completion)`, `instance_of(B, task_execution)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, supplies_arrived)`

**Interpretation 1** · conditional · open events

Hypotheses · none

```text
option(B) + instance_of(B, task_execution) + promotes(task_execution, task_completion) → promotes(B, task_completion) [u_category_promotes]
option(B) + has_goal(writer, task_completion) + promotes(B, task_completion) → pro_reason(writer, B, task_completion) [u_goal_promotes]
```

- `actual_action(writer, B)` · conditional · unopposed · roots pro_reason(writer, B, task_completion) · unanswered opposition none
- `later_outcome(writer, supplies_arrived)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, cleaning_purpose)`, `later_outcome(writer, supplies_arrived)`

Candidate replay matched the graph, steps and coverage.

### H79309.1

[HappyDB source](stories.psv#L47) · writer · Family wedding

**Problem statement**<br>
A cousin was marrying for the second time. The writer attended.

**What accounts for this behavior?**<br>
A — Skip the ceremony<br>
B — Attend the ceremony<br>
A is a proposed contrast.

**Later**<br>
The writer expressed approval of the match.

**Before the decision**<br>
`actor(writer)`, `detail(writer, cousins_second_wedding)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, approval_reported)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, approval_reported)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, cousins_second_wedding)`, `actual_action(writer, B)`, `later_outcome(writer, approval_reported)`

Candidate replay matched the graph, steps and coverage.

### H124014.1

[HappyDB source](stories.psv#L48) · group · Lunch break

**Problem statement**<br>
A nearby business was hosting an outdoor concert at lunchtime. The group attended the performance.

**What accounts for this behavior?**<br>
A — Skip the concert<br>
B — Go to the concert<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(group)`, `detail(group, lunch_break)`, `detail(group, nearby_concert)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(group, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(group, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(group, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(group, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(group, B)` · generic · unopposed · roots pro_reason(group, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(group, lunch_break)`, `detail(group, nearby_concert)`, `actual_action(group, B)`

Candidate replay matched the graph, steps and coverage.

### H57769.1

[HappyDB source](stories.psv#L49) · parent · Giving an item

**Problem statement**<br>
The parent was with a young child. The parent gave the child something.

**What accounts for this behavior?**<br>
A — Keep the item<br>
B — Give the child something<br>
A is a proposed contrast.

**Later**<br>
The parent was pleased by the child's response.

**Before the decision**<br>
`actor(parent)`, `detail(parent, parent_with_child)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(parent, B)`, `later_feeling(parent, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(parent, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(parent, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(parent, B, personal_fulfillment) [u_goal_promotes]
actual_action(parent, B) + pro_reason(parent, B, personal_fulfillment) + later_feeling(parent, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(parent, B)` · generic · unopposed · roots pro_reason(parent, B, personal_fulfillment) · unanswered opposition none
- `later_feeling(parent, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(parent, parent_with_child)`, `actual_action(parent, B)`, `later_feeling(parent, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H57769.2

[HappyDB source](stories.psv#L50) · child · Responding to a gift

**Problem statement**<br>
The parent had just given the child something. The child thanked the parent.

**What accounts for this behavior?**<br>
A — Accept without thanking<br>
B — Say thanks<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(child)`, `detail(child, received_item)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(child, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(child, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(child, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(child, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(child, B)` · generic · unopposed · roots pro_reason(child, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(child, received_item)`, `instance_of(B, direct_contact_channel)`, `actual_action(child, B)`

Candidate replay matched the graph, steps and coverage.

### H47297.1

[HappyDB source](stories.psv#L51) · group · Free ice cream

**Problem statement**<br>
Free ice cream was on offer the previous evening. The group went to get ice cream.

**What accounts for this behavior?**<br>
A — Go for ice cream<br>
B — Pass on the offer<br>
B is a proposed contrast.

**Later**<br>
The writer described a very enjoyable experience.

**Before the decision**<br>
`actor(group)`, `detail(group, free_ice_cream)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(group, A)`, `later_outcome(group, writer_pleased)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(group, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(group, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(group, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(group, A)` · generic · unopposed · roots pro_reason(group, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(group, writer_pleased)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(group, free_ice_cream)`, `actual_action(group, A)`, `later_outcome(group, writer_pleased)`

Candidate replay matched the graph, steps and coverage.

### H69977.1

[HappyDB source](stories.psv#L52) · writer · Dance audition

**Problem statement**<br>
The aim of the trip was to audition for a dance company. The writer made the trip with friends.

**What accounts for this behavior?**<br>
A — Stay home<br>
B — Travel with friends to New York<br>
A is a proposed contrast.

**Later**<br>
The audition result is unknown.

**Before the decision**<br>
`actor(writer)`, `detail(writer, audition_purpose)`, `has_goal(writer, task_completion)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `instance_of(B, task_execution)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(B) + instance_of(B, task_execution) + promotes(task_execution, task_completion) → promotes(B, task_completion) [u_category_promotes]
option(B) + has_goal(writer, task_completion) + promotes(B, task_completion) → pro_reason(writer, B, task_completion) [u_goal_promotes]
```

- `actual_action(writer, B)` · conditional · unopposed · roots pro_reason(writer, B, task_completion) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, audition_purpose)`

Candidate replay matched the graph, steps and coverage.

### H81569.1

[HappyDB source](stories.psv#L53) · writer · Beach outing

**Problem statement**<br>
The writer was with their wife. The writer walked with their wife on the beach.

**What accounts for this behavior?**<br>
A — Take a walk together<br>
B — Skip the walk<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, with_spouse)`, `has_property(A, physical_exertion)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`, `outweighs(writer, personal_fulfillment, physical_cost)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_property(A, physical_exertion) + imposes_cost(physical_exertion, physical_cost) → has_cost(A, physical_cost) [u_property_cost]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
actor(writer) + has_cost(A, physical_cost) + avoids(B, A) → con_reason(writer, A, physical_cost) [u_cost_deters]
actor(writer) + has_cost(A, physical_cost) + avoids(B, A) → pro_reason(writer, B, physical_cost) [u_cost_deters]
pro_reason(writer, A, personal_fulfillment) + con_reason(writer, A, physical_cost) → tension(writer, A, personal_fulfillment, physical_cost) [u_competing_forces]
tension(writer, A, personal_fulfillment, physical_cost) + actual_action(writer, A) + outweighs(writer, personal_fulfillment, physical_cost) → explains(actual_action, A, personal_fulfillment) [u_connect_action_precedence]
```

- `actual_action(writer, A)` · generic · rule · roots explains(actual_action, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, with_spouse)`, `has_property(A, physical_exertion)`, `actual_action(writer, A)`

Candidate replay matched the graph, steps and coverage.

### H30008.1

[HappyDB source](stories.psv#L54) · writer · Phone purchase

**Problem statement**<br>
No circumstances of the purchase are given. The writer bought a phone during the previous month.

**What accounts for this behavior?**<br>
A — Defer the purchase<br>
B — Buy a new phone<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### H46100.1

[HappyDB source](stories.psv#L55) · writer · Shopping trip

**Problem statement**<br>
No reason for the trip was given. The writer went shopping.

**What accounts for this behavior?**<br>
A — Go to the grocery store<br>
B — Do not go<br>
B is a proposed contrast.

**Later**<br>
Only there did they notice a strawberry sale.

**Before the decision**<br>
`actor(writer)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, sale_noticed)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, sale_noticed)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `actual_action(writer, A)`, `later_outcome(writer, sale_noticed)`

Candidate replay matched the graph, steps and coverage.

### Sb857s5.1

[Scruples source](stories.psv#L56) · girlfriend · Repeated requests

**Problem statement**<br>
The writer drinks alcohol. She repeatedly asked the writer to stop.

**What accounts for this behavior?**<br>
A — Ask the writer to stop drinking<br>
B — Leave drinking unmentioned<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(girlfriend)`, `detail(girlfriend, partners_drinking)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(girlfriend, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(girlfriend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(girlfriend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(girlfriend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(girlfriend, A)` · generic · unopposed · roots pro_reason(girlfriend, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(girlfriend, partners_drinking)`, `instance_of(A, direct_contact_channel)`, `actual_action(girlfriend, A)`

Candidate replay matched the graph, steps and coverage.

### Sb857s5.2

[Scruples source](stories.psv#L57) · writer · Repeated counterrequests

**Problem statement**<br>
The writer wanted a change in the girlfriend's weight. She had repeatedly raised the drinking issue. The writer repeatedly asked her to stop eating.

**What accounts for this behavior?**<br>
A — Leave eating unmentioned<br>
B — Ask her to change her eating<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, weight_change_requested)`, `detail(writer, earlier_drinking_requests)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, weight_change_requested)`, `detail(writer, earlier_drinking_requests)`, `instance_of(B, direct_contact_channel)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sb857s5.3

[Scruples source](stories.psv#L58) · writer · Proposed bargain

**Problem statement**<br>
Both partners had requested changes for years. The writer offered to stop drinking if she went to the gym.

**What accounts for this behavior?**<br>
A — Suggest a reciprocal commitment<br>
B — Continue making separate requests<br>
Both alternatives appear in the account.

**Later**<br>
Neither agreement nor follow-through is reported.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, years_of_requests)`, `instance_of(A, direct_contact_channel)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, conditional_offer)`, `actual_action(writer, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, years_of_requests)`, `instance_of(A, direct_contact_channel)`, `instance_of(B, direct_contact_channel)`, `at_decision(writer, conditional_offer)`, `actual_action(writer, A)`

Candidate replay matched the graph, steps and coverage.

### Samx6un.1

[Scruples source](stories.psv#L59) · mother · Repeatedly locating a remote

**Problem statement**<br>
The mother regularly wanted to locate the television remote. She asked the writer daily.

**What accounts for this behavior?**<br>
A — Look for it on her own<br>
B — Ask the writer<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(mother)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(mother, missing_remote)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(mother, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(mother, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(mother, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(mother, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(mother, B)` · generic · unopposed · roots pro_reason(mother, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(mother, missing_remote)`, `instance_of(B, direct_contact_channel)`, `actual_action(mother, B)`

Candidate replay matched the graph, steps and coverage.

### Samx6un.2

[Scruples source](stories.psv#L60) · writer · Reply to the request

**Problem statement**<br>
The writer was fed up with daily requests to find the remote. The writer directed the mother to search herself.

**What accounts for this behavior?**<br>
A — Continue helping with the search<br>
B — Tell the mother to find it herself<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, daily_requests)`, `detail(writer, fed_up)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `has_property(A, social_emotional_friction)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · unsupported · open events

Hypotheses · none

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(A) + has_property(A, social_emotional_friction) + imposes_cost(social_emotional_friction, emotional_cost) → has_cost(A, emotional_cost) [u_property_cost]
actor(writer) + has_cost(A, emotional_cost) + avoids(B, A) → con_reason(writer, A, emotional_cost) [u_cost_deters]
actor(writer) + has_cost(A, emotional_cost) + avoids(B, A) → pro_reason(writer, B, emotional_cost) [u_cost_deters]
```

- `actual_action(writer, B)` · unsupported · unopposed · roots pro_reason(writer, B, emotional_cost) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, daily_requests)`, `detail(writer, fed_up)`, `instance_of(B, direct_contact_channel)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sb9zglc.1

[Scruples source](stories.psv#L61) · sister · Late pickup request

**Problem statement**<br>
The sister was planning a late party with friends. She asked for a pickup at two in the morning.

**What accounts for this behavior?**<br>
A — Request a ride from the writer<br>
B — Arrange another ride<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(sister)`, `detail(sister, late_party)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(sister, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(sister, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(sister, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(sister, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(sister, A)` · generic · unopposed · roots pro_reason(sister, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(sister, late_party)`, `instance_of(A, direct_contact_channel)`, `actual_action(sister, A)`

Candidate replay matched the graph, steps and coverage.

### Sb9zglc.2

[Scruples source](stories.psv#L62) · writer · Reply to a pickup request

**Problem statement**<br>
The sister requested a two o'clock pickup. The writer planned to leave early for a gaming tournament. The writer voiced reluctance and suggested the sister arrange to go home herself.

**What accounts for this behavior?**<br>
A — Agree to the pickup<br>
B — Decline the request<br>
Both alternatives appear in the account.

**Later**<br>
The sister was angry and interpreted this as favoring the tournament. Actual transport is unknown.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, pickup_at_two)`, `detail(writer, early_departure)`, `instance_of(A, altruistic_support)`

**Context**<br>
`has_property(A, time_opportunity_cost)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, transport_suggestion)`, `actual_action(writer, B)`, `later_outcome(writer, sister_angry)`

**Interpretation 1** · unsupported · open events

Hypotheses · none

```text
option(A) + instance_of(A, altruistic_support) + promotes(altruistic_support, help_others) → promotes(A, help_others) [u_category_promotes]
option(A) + has_property(A, time_opportunity_cost) + imposes_cost(time_opportunity_cost, time_cost) → has_cost(A, time_cost) [u_property_cost]
actor(writer) + has_cost(A, time_cost) + avoids(B, A) → con_reason(writer, A, time_cost) [u_cost_deters]
actor(writer) + has_cost(A, time_cost) + avoids(B, A) → pro_reason(writer, B, time_cost) [u_cost_deters]
```

- `actual_action(writer, B)` · unsupported · unopposed · roots pro_reason(writer, B, time_cost) · unanswered opposition none
- `later_outcome(writer, sister_angry)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, pickup_at_two)`, `detail(writer, early_departure)`, `instance_of(A, altruistic_support)`, `at_decision(writer, transport_suggestion)`, `actual_action(writer, B)`, `later_outcome(writer, sister_angry)`

Candidate replay matched the graph, steps and coverage.

### Sb50dv3.1

[Scruples source](stories.psv#L63) · writer · Wedding guest list

**Problem statement**<br>
The wedding was approaching and the writer had to limit the guest list. The writer invited about 155 people and initially left others out.

**What accounts for this behavior?**<br>
A — Invite the selected group only<br>
B — Include the people initially cut<br>
Both alternatives appear in the account.

**Later**<br>
Several declined. Extending new invitations remains a question.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, upcoming_wedding)`, `detail(writer, guest_limit)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, declines)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, declines)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, upcoming_wedding)`, `detail(writer, guest_limit)`, `actual_action(writer, A)`, `later_outcome(writer, declines)`

Candidate replay matched the graph, steps and coverage.

### Sa3ov58.1

[Scruples source](stories.psv#L64) · writer · Ending a dating relationship

**Problem statement**<br>
By the third date the writer liked the other person's personality but felt no attraction. The writer ended things, citing personal problems and lack of readiness.

**What accounts for this behavior?**<br>
A — Continue dating<br>
B — Tell the date the relationship was not working<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, third_date)`, `detail(writer, likes_personality)`, `detail(writer, no_attraction)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, readiness_statement)`, `actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, third_date)`, `detail(writer, likes_personality)`, `detail(writer, no_attraction)`, `instance_of(B, direct_contact_channel)`, `at_decision(writer, readiness_statement)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sb4niej.1

[Scruples source](stories.psv#L65) · writer · Warning a child

**Problem statement**<br>
A child was playing in loose stones and the writer wanted to prevent an injury. The writer cautioned the child.

**What accounts for this behavior?**<br>
A — Warn the child to be careful<br>
B — Stay silent<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, loose_stones)`, `has_goal(writer, safety)`, `instance_of(A, safe_action)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(A) + instance_of(A, safe_action) + promotes(safe_action, safety) → promotes(A, safety) [u_category_promotes]
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + has_goal(writer, safety) + promotes(A, safety) → pro_reason(writer, A, safety) [u_goal_promotes]
```

- `actual_action(writer, A)` · conditional · unopposed · roots pro_reason(writer, A, safety) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, loose_stones)`, `instance_of(A, direct_contact_channel)`

Candidate replay matched the graph, steps and coverage.

### Sb4niej.2

[Scruples source](stories.psv#L66) · manager · Responding to the reported warning

**Problem statement**<br>
A child had been playing in gravel. The manager treated the warning as a prohibition, which the writer disputes. The manager said the child could play there and asked for an apology to the mother.

**What accounts for this behavior?**<br>
A — Take no further action<br>
B — Text the writer requesting an apology<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(manager)`, `detail(manager, reported_prohibition)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(manager, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(manager, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(manager, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(manager, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(manager, B)` · generic · unopposed · roots pro_reason(manager, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(manager, reported_prohibition)`, `instance_of(B, direct_contact_channel)`, `actual_action(manager, B)`

Candidate replay matched the graph, steps and coverage.

### Sb4niej.3

[Scruples source](stories.psv#L67) · writer · Reply to the manager

**Problem statement**<br>
The manager requested an apology for a ban. The writer says they issued a caution only. The writer had given no apology, citing the disputed wording.

**What accounts for this behavior?**<br>
A — Apologize<br>
B — Withhold the apology<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, apology_requested)`, `detail(writer, disputed_prohibition)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, denied_saying_it)`, `actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, apology_requested)`, `detail(writer, disputed_prohibition)`, `at_decision(writer, denied_saying_it)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Say84ri.1

[Scruples source](stories.psv#L68) · writer · Textbook sale

**Problem statement**<br>
The writer offered a textbook online. The writer sold it and offered a refund if the edition proved wrong.

**What accounts for this behavior?**<br>
A — Keep the book<br>
B — Sell the book<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, online_textbook)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, conditional_refund_offer)`, `actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, online_textbook)`, `at_decision(writer, conditional_refund_offer)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Say84ri.2

[Scruples source](stories.psv#L69) · buyer · Refund request

**Problem statement**<br>
Two months passed after a conditional refund offer. The buyer said it was the wrong edition. The buyer sought a refund.

**What accounts for this behavior?**<br>
A — Request a refund<br>
B — Keep the book without a claim<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(buyer)`, `detail(buyer, conditional_refund_offer)`, `detail(buyer, reported_edition_error)`, `detail(buyer, two_month_interval)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(buyer, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(buyer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(buyer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(buyer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(buyer, A)` · generic · unopposed · roots pro_reason(buyer, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(buyer, conditional_refund_offer)`, `detail(buyer, reported_edition_error)`, `detail(buyer, two_month_interval)`, `instance_of(A, direct_contact_channel)`, `actual_action(buyer, A)`

Candidate replay matched the graph, steps and coverage.

### Say84ri.3

[Scruples source](stories.psv#L70) · writer · Responding to the claim

**Problem statement**<br>
The writer had offered a refund for the wrong edition. Two months later the buyer invoked the condition. The actual edition is unverified. The seller refused the refund.

**What accounts for this behavior?**<br>
A — Reject the claim<br>
B — Refund the buyer<br>
Both alternatives appear in the account.

**Later**<br>
The writer felt bad about it.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, conditional_refund_offer)`, `detail(writer, edition_unverified)`, `detail(writer, two_month_interval)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_feeling(writer, felt_bad)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_bad)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, conditional_refund_offer)`, `detail(writer, edition_unverified)`, `detail(writer, two_month_interval)`, `actual_action(writer, A)`, `later_feeling(writer, felt_bad)`

Candidate replay matched the graph, steps and coverage.

### Sahj8na.1

[Scruples source](stories.psv#L71) · writer · First dispute over loud music

**Problem statement**<br>
The younger brothers were fighting over loud music. The writer intervened and made the listener use headphones.

**What accounts for this behavior?**<br>
A — Leave the brothers to settle it<br>
B — Intervene and require headphones<br>
A is a proposed contrast.

**Later**<br>
The dispute initially stopped.

**Before the decision**<br>
`actor(writer)`, `detail(writer, dispute)`, `detail(writer, loud_music)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, quarrel_stopped)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, quarrel_stopped)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, dispute)`, `detail(writer, loud_music)`, `instance_of(B, direct_contact_channel)`, `actual_action(writer, B)`, `later_outcome(writer, quarrel_stopped)`

Candidate replay matched the graph, steps and coverage.

### Sahj8na.2

[Scruples source](stories.psv#L72) · mother · After the first dispute

**Problem statement**<br>
Several minutes had passed since the brothers stopped fighting. The mother asked about the incident and reprimanded the brothers.

**What accounts for this behavior?**<br>
A — Question and scold the brothers<br>
B — Leave the matter alone<br>
B is a proposed contrast.

**Later**<br>
They started fighting again.

**Before the decision**<br>
`actor(mother)`, `detail(mother, dispute_ended)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(mother, A)`, `later_outcome(mother, quarrel_resumed)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(mother, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(mother, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(mother, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(mother, A)` · generic · unopposed · roots pro_reason(mother, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(mother, quarrel_resumed)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(mother, dispute_ended)`, `instance_of(A, direct_contact_channel)`, `actual_action(mother, A)`, `later_outcome(mother, quarrel_resumed)`

Candidate replay matched the graph, steps and coverage.

### Sahj8na.3

[Scruples source](stories.psv#L73) · writer · After the dispute resumed

**Problem statement**<br>
The brothers had resumed fighting after the mother's intervention. The writer questioned why the mother reopened the matter.

**What accounts for this behavior?**<br>
A — Say nothing<br>
B — Challenge the intervention<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, dispute_resumed)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, dispute_resumed)`, `instance_of(B, direct_contact_channel)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sahj8na.4

[Scruples source](stories.psv#L74) · mother · Responding to the challenge

**Problem statement**<br>
The writer had criticized her intervention. The mother told the writer to stop talking.

**What accounts for this behavior?**<br>
A — Tell the writer to be quiet<br>
B — Explain her intervention<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(mother)`, `detail(mother, intervention_challenged)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `instance_of(B, direct_contact_channel)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(mother, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(mother, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(A) + has_goal(mother, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(mother, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(mother, A)` · generic · unopposed · roots pro_reason(mother, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(mother, intervention_challenged)`, `instance_of(A, direct_contact_channel)`, `actual_action(mother, A)`

Candidate replay matched the graph, steps and coverage.

### Sall26k.1

[Scruples source](stories.psv#L75) · girlfriend · Party question

**Problem statement**<br>
Friends jokingly proposed a paid kiss at a party. The girlfriend asked her partner if that would be acceptable.

**What accounts for this behavior?**<br>
A — Ask the partner for their view<br>
B — Leave the joke unanswered<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(girlfriend)`, `detail(girlfriend, party_joke)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(girlfriend, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(girlfriend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(girlfriend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(girlfriend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(girlfriend, A)` · generic · unopposed · roots pro_reason(girlfriend, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(girlfriend, party_joke)`, `instance_of(A, direct_contact_channel)`, `actual_action(girlfriend, A)`

Candidate replay matched the graph, steps and coverage.

### Sall26k.2

[Scruples source](stories.psv#L76) · writer · Reply to the question

**Problem statement**<br>
The girlfriend asked the writer for an opinion on the joke. The writer said it would be uncomfortable.

**What accounts for this behavior?**<br>
A — Say it would be acceptable<br>
B — Express discomfort<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, opinion_requested)`, `instance_of(A, direct_contact_channel)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, discomfort)`, `actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, opinion_requested)`, `instance_of(A, direct_contact_channel)`, `instance_of(B, direct_contact_channel)`, `at_decision(writer, discomfort)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sall26k.3

[Scruples source](stories.psv#L77) · girlfriend · Reaction to the reply

**Problem statement**<br>
Her partner had voiced discomfort about the proposal. She described her partner as controlling.

**What accounts for this behavior?**<br>
A — Accept the reply without comment<br>
B — Criticize the reply<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(girlfriend)`, `detail(girlfriend, partner_discomfort)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(girlfriend, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(girlfriend, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(girlfriend, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(girlfriend, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(girlfriend, B)` · generic · unopposed · roots pro_reason(girlfriend, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(girlfriend, partner_discomfort)`, `instance_of(B, direct_contact_channel)`, `actual_action(girlfriend, B)`

Candidate replay matched the graph, steps and coverage.

### Sa52hld.1

[Scruples source](stories.psv#L78) · friend · Money request

**Problem statement**<br>
The friend sought forty dollars that day. The friend requested money while allowing a refusal.

**What accounts for this behavior?**<br>
A — Ask the writer for money<br>
B — Leave the writer out of it<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(friend)`, `detail(friend, money_sought)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(friend, refusal_permitted)`, `actual_action(friend, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(friend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(friend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, A)` · generic · unopposed · roots pro_reason(friend, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, money_sought)`, `instance_of(A, direct_contact_channel)`, `at_decision(friend, refusal_permitted)`, `actual_action(friend, A)`

Candidate replay matched the graph, steps and coverage.

### Sa52hld.2

[Scruples source](stories.psv#L79) · writer · Reply about money

**Problem statement**<br>
The friend asked for forty dollars and said declining would be acceptable. The writer declined, expressed discomfort and asked for no more such requests.

**What accounts for this behavior?**<br>
A — Send the money<br>
B — Decline the transfer<br>
Both alternatives appear in the account.

**Later**<br>
The friend accepted the reply. The writer felt guilty and described the sum as small.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, forty_requested)`, `detail(writer, permitted_to_decline)`, `instance_of(A, altruistic_support)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, discomfort)`, `at_decision(writer, no_future_requests)`, `actual_action(writer, B)`, `later_feeling(writer, felt_bad)`, `later_outcome(writer, friend_accepted)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(A) + instance_of(A, altruistic_support) + promotes(altruistic_support, help_others) → promotes(A, help_others) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_bad)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(writer, friend_accepted)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, forty_requested)`, `detail(writer, permitted_to_decline)`, `instance_of(A, altruistic_support)`, `at_decision(writer, discomfort)`, `at_decision(writer, no_future_requests)`, `actual_action(writer, B)`, `later_feeling(writer, felt_bad)`, `later_outcome(writer, friend_accepted)`

Candidate replay matched the graph, steps and coverage.

### Sapo1k5.1

[Scruples source](stories.psv#L80) · writer · Online game invitation

**Problem statement**<br>
The writer plays to relax and have fun. The writer invited a coworker to an online game.

**What accounts for this behavior?**<br>
A — Invite the coworker to play<br>
B — Play without inviting the coworker<br>
B is a proposed contrast.

**Later**<br>
The coworker's child appeared instead. The writer found it unrewarding. Whether they refused to play is open.

**Before the decision**<br>
`actor(writer)`, `detail(writer, relaxation_purpose)`, `detail(writer, recreation_purpose)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, child_appeared)`, `later_feeling(writer, felt_bad)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, child_appeared)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, felt_bad)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, relaxation_purpose)`, `detail(writer, recreation_purpose)`, `instance_of(A, direct_contact_channel)`, `actual_action(writer, A)`, `later_outcome(writer, child_appeared)`, `later_feeling(writer, felt_bad)`

Candidate replay matched the graph, steps and coverage.

### S9vlv0a.1

[Scruples source](stories.psv#L81) · couple · Birthday gift

**Problem statement**<br>
A friend's birthday was coming up. The couple prepared a card with money.

**What accounts for this behavior?**<br>
A — Prepare a cash gift<br>
B — Prepare no cash gift<br>
Both alternatives appear in the account.

**Later**<br>
The writer later considered changing the gift. No revision was confirmed.

**Before the decision**<br>
`actor(couple)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(couple, friends_birthday)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(couple, A)`, `later_outcome(couple, reconsideration)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(couple, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(couple, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(couple, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(couple, A)` · generic · unopposed · roots pro_reason(couple, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(couple, reconsideration)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(couple, friends_birthday)`, `actual_action(couple, A)`, `later_outcome(couple, reconsideration)`

Candidate replay matched the graph, steps and coverage.

### S9vlv0a.2

[Scruples source](stories.psv#L82) · friend · Party arrangements

**Problem statement**<br>
A birthday party was imminent. The host decided against snacks, other drinks and special activities.

**What accounts for this behavior?**<br>
A — Provide only water<br>
B — Provide snacks and activities<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(friend)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(friend, birthday_party)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(friend, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(friend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(friend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, A)` · generic · unopposed · roots pro_reason(friend, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, birthday_party)`, `actual_action(friend, A)`

Candidate replay matched the graph, steps and coverage.

### Saafm0t.1

[Scruples source](stories.psv#L83) · wife · Contact with a former partner

**Problem statement**<br>
The writer and wife were married. The wife became involved with a former partner and maintained contact by email.

**What accounts for this behavior?**<br>
A — Pursue a relationship with the former partner<br>
B — Refrain from the relationship<br>
B is a proposed contrast.

**Later**<br>
The writer later described difficulty trusting her.

**Before the decision**<br>
`actor(wife)`, `detail(wife, marriage)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(wife, A)`, `later_outcome(wife, lost_trust)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(wife, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(wife, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(wife, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(wife, A)` · generic · unopposed · roots pro_reason(wife, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(wife, lost_trust)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(wife, marriage)`, `instance_of(A, direct_contact_channel)`, `actual_action(wife, A)`, `later_outcome(wife, lost_trust)`

Candidate replay matched the graph, steps and coverage.

### Saafm0t.2

[Scruples source](stories.psv#L84) · writer · Checking the phone

**Problem statement**<br>
The writer wanted to regain trust after learning of the relationship. The wife permitted phone access. The writer checked the wife's phone.

**What accounts for this behavior?**<br>
A — Refrain from checking<br>
B — Check the phone<br>
A is a proposed contrast.

**Later**<br>
The wife was angry and pointed to earlier apologies. This bothered the writer.

**Before the decision**<br>
`actor(writer)`, `detail(writer, earlier_relationship)`, `detail(writer, regain_trust)`, `detail(writer, permission)`, `feasible(writer, B)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, partner_angry)`, `later_feeling(writer, felt_bad)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, partner_angry)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, felt_bad)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, earlier_relationship)`, `detail(writer, regain_trust)`, `detail(writer, permission)`, `feasible(writer, B)`, `actual_action(writer, B)`, `later_outcome(writer, partner_angry)`, `later_feeling(writer, felt_bad)`

Candidate replay matched the graph, steps and coverage.

### Saynz17.1

[Scruples source](stories.psv#L85) · student · School entrance

**Problem statement**<br>
The student arrived at a door before three others. She held the door and insisted on doing so.

**What accounts for this behavior?**<br>
A — Proceed without holding it<br>
B — Hold the door for the others<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(student)`, `detail(student, arrived_first)`, `instance_of(B, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(student, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(student, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, altruistic_support) + promotes(altruistic_support, help_others) → promotes(B, help_others) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(student, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(student, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(student, B)` · generic · unopposed · roots pro_reason(student, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(student, arrived_first)`, `instance_of(B, altruistic_support)`, `actual_action(student, B)`

Candidate replay matched the graph, steps and coverage.

### Saynz17.2

[Scruples source](stories.psv#L86) · writer · Accepting help at the door

**Problem statement**<br>
The student reached the door first and insisted on holding it open. The writer accepted the help.

**What accounts for this behavior?**<br>
A — Let the student hold it<br>
B — Hold the door for the student<br>
Both alternatives appear in the account.

**Later**<br>
The writer later expressed misgivings.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, other_student_arrived_first)`, `detail(writer, insisted_on_help)`, `instance_of(B, altruistic_support)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_feeling(writer, mixed)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(B) + instance_of(B, altruistic_support) + promotes(altruistic_support, help_others) → promotes(B, help_others) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, mixed)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, other_student_arrived_first)`, `detail(writer, insisted_on_help)`, `instance_of(B, altruistic_support)`, `actual_action(writer, A)`, `later_feeling(writer, mixed)`

Candidate replay matched the graph, steps and coverage.

### Saynz17.3

[Scruples source](stories.psv#L87) · bystander · Reacting at the entrance

**Problem statement**<br>
The bystander saw a student with a disability holding the door for others. The bystander shouted that the others should have held the door instead.

**What accounts for this behavior?**<br>
A — Rebuke the group<br>
B — Do not intervene<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(bystander)`, `detail(bystander, door_held_by_student)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(bystander, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(bystander, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(bystander, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(bystander, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(bystander, A)` · generic · unopposed · roots pro_reason(bystander, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(bystander, door_held_by_student)`, `instance_of(A, direct_contact_channel)`, `actual_action(bystander, A)`

Candidate replay matched the graph, steps and coverage.

### Sa2ixoz.1

[Scruples source](stories.psv#L88) · writer · Room delivery request

**Problem statement**<br>
Red wine was delivered daily at the hotel and the guest disliked it. The guest asked for an alternative.

**What accounts for this behavior?**<br>
A — Ask for a different drink<br>
B — Keep the arrangement without asking<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, daily_delivery)`, `detail(writer, dislikes_wine)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, daily_delivery)`, `detail(writer, dislikes_wine)`, `instance_of(A, direct_contact_channel)`, `actual_action(writer, A)`

Candidate replay matched the graph, steps and coverage.

### Sa2ixoz.2

[Scruples source](stories.psv#L89) · staff · Reply to the guest

**Problem statement**<br>
The guest requested a different drink. The hotel only provided red wine for such deliveries. Staff told the guest that red wine was the sole alcoholic delivery.

**What accounts for this behavior?**<br>
A — Tell the guest only red wine is supplied<br>
B — Offer another drink<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(staff)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(staff, request_for_alternative)`, `detail(staff, delivery_policy)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(staff, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(staff, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(staff, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(staff, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(staff, A)` · generic · unopposed · roots pro_reason(staff, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(staff, request_for_alternative)`, `detail(staff, delivery_policy)`, `instance_of(A, direct_contact_channel)`, `actual_action(staff, A)`

Candidate replay matched the graph, steps and coverage.

### Sa2ixoz.3

[Scruples source](stories.psv#L90) · writer · Handling unwanted bottles

**Problem statement**<br>
The guest disliked red wine. Staff had declined a substitution and deliveries continued. The guest discarded the wine rather than returning the bottles at checkout.

**What accounts for this behavior?**<br>
A — Leave the bottles for collection<br>
B — Pour the wine away<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, dislikes_wine)`, `detail(writer, no_substitution)`, `detail(writer, continued_deliveries)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, dislikes_wine)`, `detail(writer, no_substitution)`, `detail(writer, continued_deliveries)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sacff8s.1

[Scruples source](stories.psv#L91) · writer · Requests about a friend's conduct

**Problem statement**<br>
The friend repeatedly behaved in a way the writer disliked. The writer made repeated explicit requests to stop.

**What accounts for this behavior?**<br>
A — Remain silent<br>
B — Ask the friend to stop<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, repeated_conduct)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, repeated_conduct)`, `instance_of(B, direct_contact_channel)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sacff8s.2

[Scruples source](stories.psv#L92) · friend · Response to repeated requests

**Problem statement**<br>
The writer had repeatedly objected to a behavior. The friend continued.

**What accounts for this behavior?**<br>
A — Continue the behavior<br>
B — Stop the behavior<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(friend)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(friend, repeated_objections)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(friend, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(friend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(friend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, A)` · generic · unopposed · roots pro_reason(friend, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, repeated_objections)`, `actual_action(friend, A)`

Candidate replay matched the graph, steps and coverage.

### Sacff8s.3

[Scruples source](stories.psv#L93) · writer · Contact with the friend

**Problem statement**<br>
The conduct continued despite repeated requests. The writer described reaching a limit. The writer broke off contact.

**What accounts for this behavior?**<br>
A — Maintain contact<br>
B — End contact<br>
A is a proposed contrast.

**Later**<br>
The writer thought the friend seemed sorry and expressed reluctance to face a repetition.

**Before the decision**<br>
`actor(writer)`, `detail(writer, conduct_continued)`, `detail(writer, reached_limit)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `has_property(A, social_emotional_friction)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, perceived_remorse)`

**Interpretation 1** · unsupported · open events

Hypotheses · none

```text
option(A) + has_property(A, social_emotional_friction) + imposes_cost(social_emotional_friction, emotional_cost) → has_cost(A, emotional_cost) [u_property_cost]
actor(writer) + has_cost(A, emotional_cost) + avoids(B, A) → con_reason(writer, A, emotional_cost) [u_cost_deters]
actor(writer) + has_cost(A, emotional_cost) + avoids(B, A) → pro_reason(writer, B, emotional_cost) [u_cost_deters]
```

- `actual_action(writer, B)` · unsupported · unopposed · roots pro_reason(writer, B, emotional_cost) · unanswered opposition none
- `later_outcome(writer, perceived_remorse)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, conduct_continued)`, `detail(writer, reached_limit)`, `actual_action(writer, B)`, `later_outcome(writer, perceived_remorse)`

Candidate replay matched the graph, steps and coverage.

### Sat7ugx.1

[Scruples source](stories.psv#L94) · writer · Allocating an unexpected bonus

**Problem statement**<br>
The writer had worked hard over the year and received an unexpected bonus of six thousand. The writer set a portion aside without telling their spouse and described feeling entitled to it.

**What accounts for this behavior?**<br>
A — Disclose the full bonus<br>
B — Keep one thousand privately<br>
A is a proposed contrast.

**Later**<br>
A possible personal purchase was speculative.

**Before the decision**<br>
`actor(writer)`, `detail(writer, year_of_work)`, `detail(writer, unexpected_bonus)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer, felt_deserving)`, `actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, year_of_work)`, `detail(writer, unexpected_bonus)`, `at_decision(writer, felt_deserving)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Saoa16l.1

[Scruples source](stories.psv#L95) · writer · Proposed Valentine's gift

**Problem statement**<br>
The girlfriend wanted to attend a concert and could not afford a ticket. She opposed her partner spending money on her. The writer decided on the gift but asked about making the purchase. No purchase is reported.

**What accounts for this behavior?**<br>
A — Do not buy the ticket<br>
B — Buy a ticket for her<br>
Both alternatives appear in the account.

**Later**<br>
Her possible anger is hypothetical.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, concert_wish)`, `detail(writer, recipient_cannot_afford)`, `detail(writer, opposes_spending)`, `instance_of(B, altruistic_support)`, `initial_plan(writer, B)`

**Context**<br>
`has_property(B, social_emotional_friction)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
none

**Interpretation 1** · unscored · open events

Hypotheses · none

```text
option(B) + instance_of(B, altruistic_support) + promotes(altruistic_support, help_others) → promotes(B, help_others) [u_category_promotes]
option(B) + has_property(B, social_emotional_friction) + imposes_cost(social_emotional_friction, emotional_cost) → has_cost(B, emotional_cost) [u_property_cost]
actor(writer) + has_cost(B, emotional_cost) + avoids(A, B) → con_reason(writer, B, emotional_cost) [u_cost_deters]
actor(writer) + has_cost(B, emotional_cost) + avoids(A, B) → pro_reason(writer, A, emotional_cost) [u_cost_deters]
```

- `initial_plan(writer, B)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, concert_wish)`, `detail(writer, recipient_cannot_afford)`, `detail(writer, opposes_spending)`, `instance_of(B, altruistic_support)`, `initial_plan(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sarfkja.1

[Scruples source](stories.psv#L96) · writer · Buying editing software

**Problem statement**<br>
The writer was interested in editing photos and had earned money doing summer jobs. The writer reported paying for the software with some of the earnings.

**What accounts for this behavior?**<br>
A — Keep the earnings<br>
B — Buy photo editing software<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, editing_interest)`, `detail(writer, earned_money)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, editing_interest)`, `detail(writer, earned_money)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sarfkja.2

[Scruples source](stories.psv#L97) · schoolmates · Software sharing

**Problem statement**<br>
The writer had paid for editing software. Other students requested copies for their computers.

**What accounts for this behavior?**<br>
A — Request copies<br>
B — Do not request copies<br>
B is a proposed contrast.

**Later**<br>
The writer expressed reluctance to share. A refusal is unconfirmed.

**Before the decision**<br>
`actor(schoolmates)`, `detail(schoolmates, paid_software)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(schoolmates, A)`, `later_outcome(schoolmates, owner_reluctant)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(schoolmates, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(schoolmates, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(schoolmates, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(schoolmates, A)` · generic · unopposed · roots pro_reason(schoolmates, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(schoolmates, owner_reluctant)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(schoolmates, paid_software)`, `instance_of(A, direct_contact_channel)`, `actual_action(schoolmates, A)`, `later_outcome(schoolmates, owner_reluctant)`

Candidate replay matched the graph, steps and coverage.

### Sagwodf.1

[Scruples source](stories.psv#L98) · sister · Making illustrated stories

**Problem statement**<br>
The sister had taken up a popular activity. The siblings shared an account. The sister made stories using screenshots.

**What accounts for this behavior?**<br>
A — Skip making stories<br>
B — Make illustrated stories<br>
A is a proposed contrast.

**Later**<br>
The screenshots appeared on the writer's phone.

**Before the decision**<br>
`actor(sister)`, `detail(sister, popular_activity)`, `detail(sister, shared_account)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(sister, B)`, `later_outcome(sister, synced_images)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(sister, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(sister, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(sister, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(sister, B)` · generic · unopposed · roots pro_reason(sister, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(sister, synced_images)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(sister, popular_activity)`, `detail(sister, shared_account)`, `actual_action(sister, B)`, `later_outcome(sister, synced_images)`

Candidate replay matched the graph, steps and coverage.

### Sagwodf.2

[Scruples source](stories.psv#L99) · writer · Managing shared screenshots

**Problem statement**<br>
The siblings shared an account and the writer disliked the stories. The images appeared on the writer's phone. The writer deleted the images.

**What accounts for this behavior?**<br>
A — Leave the images in place<br>
B — Delete the images<br>
A is a proposed contrast.

**Later**<br>
They disappeared from the sister's phone and she cried.

**Before the decision**<br>
`actor(writer)`, `detail(writer, shared_account)`, `detail(writer, disliked_stories)`, `detail(writer, images_on_phone)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, images_removed)`, `later_outcome(writer, sister_cried)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, images_removed)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(writer, sister_cried)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, shared_account)`, `detail(writer, disliked_stories)`, `detail(writer, images_on_phone)`, `actual_action(writer, B)`, `later_outcome(writer, images_removed)`, `later_outcome(writer, sister_cried)`

Candidate replay matched the graph, steps and coverage.

## Stress sample

### Sai8xi5.1

[Scruples source](stress/stories.psv#L2) · writer_and_mother · Weekend theater invitation

**Problem statement**<br>
A close friend helped after a bereavement. The writer and mother wanted to return the favor. Her birthday trip involved a long drive. They agreed to attend that weekend.

**What accounts for this behavior?**<br>
A — Decline the weekend invitation<br>
B — Agree to go on the weekend<br>
A is a proposed contrast.

**Later**<br>
Tickets were unavailable.

**Before the decision**<br>
`actor(writer_and_mother)`, `detail(writer_and_mother, earlier_help)`, `detail(writer_and_mother, desire_to_reciprocate)`, `detail(writer_and_mother, birthday)`, `has_property(B, long_travel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `occasion(reciprocity)`, `instance_of(reciprocity, social_obligation)`, `fulfills(B, honor_social_obligation)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer_and_mother, B)`, `later_outcome(writer_and_mother, tickets_unavailable)`

**Interpretation 1** · conditional · open events

Hypotheses · `outweighs(writer_and_mother, honor_social_obligation, travel_burden)`

```text
occasion(reciprocity) + instance_of(reciprocity, social_obligation) + norm_of(social_obligation, honor_social_obligation) → active_norm(reciprocity, honor_social_obligation) [u_category_norm]
option(B) + has_property(B, long_travel) + imposes_cost(long_travel, travel_burden) → has_cost(B, travel_burden) [u_property_cost]
actor(writer_and_mother) + active_norm(reciprocity, honor_social_obligation) + fulfills(B, honor_social_obligation) → expected_behavior(writer_and_mother, B, honor_social_obligation) [u_norm_expects]
expected_behavior(writer_and_mother, B, honor_social_obligation) → pro_reason(writer_and_mother, B, honor_social_obligation) [u_expectation_motivates]
actor(writer_and_mother) + has_cost(B, travel_burden) + avoids(A, B) → con_reason(writer_and_mother, B, travel_burden) [u_cost_deters]
actor(writer_and_mother) + has_cost(B, travel_burden) + avoids(A, B) → pro_reason(writer_and_mother, A, travel_burden) [u_cost_deters]
pro_reason(writer_and_mother, B, honor_social_obligation) + con_reason(writer_and_mother, B, travel_burden) → tension(writer_and_mother, B, honor_social_obligation, travel_burden) [u_competing_forces]
tension(writer_and_mother, B, honor_social_obligation, travel_burden) + actual_action(writer_and_mother, B) + outweighs(writer_and_mother, honor_social_obligation, travel_burden) → explains(actual_action, B, honor_social_obligation) [u_connect_action_precedence]
```

- `actual_action(writer_and_mother, B)` · conditional · rule · roots explains(actual_action, B, honor_social_obligation) · unanswered opposition none
- `later_outcome(writer_and_mother, tickets_unavailable)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer_and_mother, earlier_help)`, `detail(writer_and_mother, desire_to_reciprocate)`, `detail(writer_and_mother, birthday)`, `later_outcome(writer_and_mother, tickets_unavailable)`

Candidate replay matched the graph, steps and coverage.

### Sai8xi5.2

[Scruples source](stress/stories.psv#L3) · friend · Finding another theater date

**Problem statement**<br>
Tickets for the weekend had fallen through. The friend proposed Wednesday.

**What accounts for this behavior?**<br>
A — Abandon the trip<br>
B — Suggest a Wednesday trip<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(friend)`, `detail(friend, no_weekend_tickets)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(friend, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(friend, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(friend, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, B)` · generic · unopposed · roots pro_reason(friend, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, no_weekend_tickets)`, `actual_action(friend, B)`

Candidate replay matched the graph, steps and coverage.

### Sai8xi5.3

[Scruples source](stress/stories.psv#L4) · writer_and_mother · Midweek theater invitation

**Problem statement**<br>
They wanted to return a friend's help. A late show meant a two to three hour drive home before a six o'clock start at work. Both had heavy workloads. Both declined, citing the timing and journey.

**What accounts for this behavior?**<br>
A — Join on Wednesday<br>
B — Decline Wednesday<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer_and_mother)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer_and_mother, desire_to_reciprocate)`, `detail(writer_and_mother, early_work)`, `detail(writer_and_mother, heavy_workload)`, `has_property(A, long_travel)`, `has_property(A, time_opportunity_cost)`

**Context**<br>
`occasion(reciprocity)`, `instance_of(reciprocity, social_obligation)`, `fulfills(A, honor_social_obligation)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(writer_and_mother, schedule_conflict)`, `actual_action(writer_and_mother, B)`

**Interpretation 1** · conditional · all events linked

Hypotheses · `outweighs(writer_and_mother, time_cost, honor_social_obligation)`

```text
occasion(reciprocity) + instance_of(reciprocity, social_obligation) + norm_of(social_obligation, honor_social_obligation) → active_norm(reciprocity, honor_social_obligation) [u_category_norm]
option(A) + has_property(A, long_travel) + imposes_cost(long_travel, travel_burden) → has_cost(A, travel_burden) [u_property_cost]
option(A) + has_property(A, time_opportunity_cost) + imposes_cost(time_opportunity_cost, time_cost) → has_cost(A, time_cost) [u_property_cost]
actor(writer_and_mother) + active_norm(reciprocity, honor_social_obligation) + fulfills(A, honor_social_obligation) → expected_behavior(writer_and_mother, A, honor_social_obligation) [u_norm_expects]
expected_behavior(writer_and_mother, A, honor_social_obligation) → pro_reason(writer_and_mother, A, honor_social_obligation) [u_expectation_motivates]
actor(writer_and_mother) + has_cost(A, travel_burden) + avoids(B, A) → con_reason(writer_and_mother, A, travel_burden) [u_cost_deters]
actor(writer_and_mother) + has_cost(A, travel_burden) + avoids(B, A) → pro_reason(writer_and_mother, B, travel_burden) [u_cost_deters]
actor(writer_and_mother) + has_cost(A, time_cost) + avoids(B, A) → con_reason(writer_and_mother, A, time_cost) [u_cost_deters]
actor(writer_and_mother) + has_cost(A, time_cost) + avoids(B, A) → pro_reason(writer_and_mother, B, time_cost) [u_cost_deters]
pro_reason(writer_and_mother, A, honor_social_obligation) + con_reason(writer_and_mother, A, travel_burden) → tension(writer_and_mother, A, honor_social_obligation, travel_burden) [u_competing_forces]
pro_reason(writer_and_mother, A, honor_social_obligation) + con_reason(writer_and_mother, A, time_cost) → tension(writer_and_mother, A, honor_social_obligation, time_cost) [u_competing_forces]
tension(writer_and_mother, A, honor_social_obligation, time_cost) + avoids(B, A) + actual_action(writer_and_mother, B) + outweighs(writer_and_mother, time_cost, honor_social_obligation) → explains(actual_action, B, time_cost) [u_connect_avoid_precedence]
```

- `actual_action(writer_and_mother, B)` · conditional · rule · roots explains(actual_action, B, time_cost) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer_and_mother, desire_to_reciprocate)`, `detail(writer_and_mother, early_work)`, `detail(writer_and_mother, heavy_workload)`, `has_property(A, long_travel)`, `at_decision(writer_and_mother, schedule_conflict)`

Candidate replay matched the graph, steps and coverage.

**Interpretation 2** · conditional · all events linked

Hypotheses · `outweighs(writer_and_mother, travel_burden, honor_social_obligation)`

```text
occasion(reciprocity) + instance_of(reciprocity, social_obligation) + norm_of(social_obligation, honor_social_obligation) → active_norm(reciprocity, honor_social_obligation) [u_category_norm]
option(A) + has_property(A, long_travel) + imposes_cost(long_travel, travel_burden) → has_cost(A, travel_burden) [u_property_cost]
option(A) + has_property(A, time_opportunity_cost) + imposes_cost(time_opportunity_cost, time_cost) → has_cost(A, time_cost) [u_property_cost]
actor(writer_and_mother) + active_norm(reciprocity, honor_social_obligation) + fulfills(A, honor_social_obligation) → expected_behavior(writer_and_mother, A, honor_social_obligation) [u_norm_expects]
expected_behavior(writer_and_mother, A, honor_social_obligation) → pro_reason(writer_and_mother, A, honor_social_obligation) [u_expectation_motivates]
actor(writer_and_mother) + has_cost(A, travel_burden) + avoids(B, A) → con_reason(writer_and_mother, A, travel_burden) [u_cost_deters]
actor(writer_and_mother) + has_cost(A, travel_burden) + avoids(B, A) → pro_reason(writer_and_mother, B, travel_burden) [u_cost_deters]
actor(writer_and_mother) + has_cost(A, time_cost) + avoids(B, A) → con_reason(writer_and_mother, A, time_cost) [u_cost_deters]
actor(writer_and_mother) + has_cost(A, time_cost) + avoids(B, A) → pro_reason(writer_and_mother, B, time_cost) [u_cost_deters]
pro_reason(writer_and_mother, A, honor_social_obligation) + con_reason(writer_and_mother, A, travel_burden) → tension(writer_and_mother, A, honor_social_obligation, travel_burden) [u_competing_forces]
pro_reason(writer_and_mother, A, honor_social_obligation) + con_reason(writer_and_mother, A, time_cost) → tension(writer_and_mother, A, honor_social_obligation, time_cost) [u_competing_forces]
tension(writer_and_mother, A, honor_social_obligation, travel_burden) + avoids(B, A) + actual_action(writer_and_mother, B) + outweighs(writer_and_mother, travel_burden, honor_social_obligation) → explains(actual_action, B, travel_burden) [u_connect_avoid_precedence]
```

- `actual_action(writer_and_mother, B)` · conditional · rule · roots explains(actual_action, B, travel_burden) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer_and_mother, desire_to_reciprocate)`, `detail(writer_and_mother, early_work)`, `detail(writer_and_mother, heavy_workload)`, `has_property(A, time_opportunity_cost)`, `at_decision(writer_and_mother, schedule_conflict)`

Candidate replay matched the graph, steps and coverage.

### Sb53lbz.1

[Scruples source](stress/stories.psv#L5) · writer · Original housewarming offer

**Problem statement**<br>
A friend requested a lamp after the writer asked about needs. The price of thirty dollars seemed reasonable. The writer agreed. No purchase was made at that point.

**What accounts for this behavior?**<br>
A — Decline to promise a lamp<br>
B — Agree to provide the lamp<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, requested_lamp)`, `detail(writer, acceptable_price)`, `instance_of(B, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, altruistic_support) + promotes(altruistic_support, help_others) → promotes(B, help_others) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, requested_lamp)`, `detail(writer, acceptable_price)`, `instance_of(B, altruistic_support)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sb53lbz.2

[Scruples source](stress/stories.psv#L6) · friend · Revised gift request

**Problem statement**<br>
The friend had sent a link to a lamp and had received agreement. She requested a game priced at twice as much.

**What accounts for this behavior?**<br>
A — Keep the lamp request<br>
B — Request a game instead<br>
Both alternatives appear in the account.

**Later**<br>
The writer questioned the usefulness and cost. No answer was reported.

**Before the decision**<br>
`actor(friend)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(friend, lamp_already_agreed)`, `detail(friend, game_costs_twice_as_much)`, `initial_plan(friend, A)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`changed_mind(friend, A, B)`, `actual_action(friend, B)`, `later_outcome(friend, recipient_reservations)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(B, valued_activity)`, `salience_shift(friend, personal_fulfillment)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(friend, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(friend, B, personal_fulfillment) [u_goal_promotes]
initial_plan(friend, A) + changed_mind(friend, A, B) + pro_reason(friend, B, personal_fulfillment) + salience_shift(friend, personal_fulfillment) → explains(changed_mind, B, personal_fulfillment) [u_connect_reversal]
```

- `initial_plan(friend, A)` · unresolved · noLink · roots none · unanswered opposition none
- `changed_mind(friend, A, B)` · generic · rule · roots explains(changed_mind, B, personal_fulfillment) · unanswered opposition none
- `actual_action(friend, B)` · generic · unopposed · roots pro_reason(friend, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(friend, recipient_reservations)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, lamp_already_agreed)`, `detail(friend, game_costs_twice_as_much)`, `initial_plan(friend, A)`, `changed_mind(friend, A, B)`, `actual_action(friend, B)`, `later_outcome(friend, recipient_reservations)`

Candidate replay matched the graph, steps and coverage.

### Sas7o9a.1

[Scruples source](stress/stories.psv#L7) · couple · Childcare arrangement

**Problem statement**<br>
One parent earned more and local childcare was described as too expensive. They agreed on care by the father.

**What accounts for this behavior?**<br>
A — Pay for outside childcare<br>
B — Have the father provide care<br>
Both alternatives appear in the account.

**Later**<br>
He provided care over many years.

**Before the decision**<br>
`actor(couple)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(couple, earnings_difference)`, `has_property(A, high_expense)`

**Context**<br>
none

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(couple, B)`, `later_outcome(couple, continued_childcare)`

**Interpretation 1** · supported · open events

Hypotheses · none

```text
option(A) + has_property(A, high_expense) + imposes_cost(high_expense, monetary_cost) → has_cost(A, monetary_cost) [u_property_cost]
actor(couple) + has_cost(A, monetary_cost) + avoids(B, A) → con_reason(couple, A, monetary_cost) [u_cost_deters]
actor(couple) + has_cost(A, monetary_cost) + avoids(B, A) → pro_reason(couple, B, monetary_cost) [u_cost_deters]
```

- `actual_action(couple, B)` · supported · unopposed · roots pro_reason(couple, B, monetary_cost) · unanswered opposition none
- `later_outcome(couple, continued_childcare)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(couple, earnings_difference)`, `later_outcome(couple, continued_childcare)`

Candidate replay matched the graph, steps and coverage.

### Sas7o9a.2

[Scruples source](stress/stories.psv#L8) · writer · Considering a change in work

**Problem statement**<br>
The writer thought the children no longer needed supervision and said the household could use more income. The writer asked him to seek a job.

**What accounts for this behavior?**<br>
A — Ask the husband to find employment<br>
B — Keep the arrangement without asking<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, children_older)`, `detail(writer, income_need)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, children_older)`, `detail(writer, income_need)`, `instance_of(A, direct_contact_channel)`, `actual_action(writer, A)`

Candidate replay matched the graph, steps and coverage.

### Sas7o9a.3

[Scruples source](stress/stories.psv#L9) · husband · Reply about employment

**Problem statement**<br>
The wife asked him to find a job after many years of caring for the children. The husband objected, saying the children still needed him and the request was unfair.

**What accounts for this behavior?**<br>
A — Object to the request<br>
B — Accept the request<br>
Both alternatives appear in the account.

**Later**<br>
The spouses disagreed over the contribution of the care work.

**Before the decision**<br>
`actor(husband)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(husband, long_care_period)`, `detail(husband, request_to_work)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(husband, children_still_need_care)`, `at_decision(husband, unfair_request)`, `actual_action(husband, A)`, `later_outcome(husband, disagreement)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(husband, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(husband, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(husband, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(husband, A)` · generic · unopposed · roots pro_reason(husband, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(husband, disagreement)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(husband, long_care_period)`, `detail(husband, request_to_work)`, `at_decision(husband, children_still_need_care)`, `at_decision(husband, unfair_request)`, `actual_action(husband, A)`, `later_outcome(husband, disagreement)`

Candidate replay matched the graph, steps and coverage.

### Sanh1tz.1

[Scruples source](stress/stories.psv#L10) · buyer · Used car agreement

**Problem statement**<br>
The buyer expected to resell a vehicle soon. The parties agreed on a price of nine hundred dollars with installment payments.

**What accounts for this behavior?**<br>
A — Decline the purchase<br>
B — Agree to the purchase<br>
A is a proposed contrast.

**Later**<br>
The buyer discovered missing parts and incorrect ownership documents. Resale was blocked and obtaining title would cost at least two hundred dollars.

**Before the decision**<br>
`actor(buyer)`, `detail(buyer, resale_intention)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(buyer, B)`, `later_outcome(buyer, missing_parts)`, `later_outcome(buyer, incorrect_documents)`, `later_outcome(buyer, resale_blocked)`, `later_outcome(buyer, title_cost)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(buyer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(buyer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(buyer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(buyer, B)` · generic · unopposed · roots pro_reason(buyer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(buyer, missing_parts)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(buyer, incorrect_documents)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(buyer, resale_blocked)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(buyer, title_cost)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(buyer, resale_intention)`, `actual_action(buyer, B)`, `later_outcome(buyer, missing_parts)`, `later_outcome(buyer, incorrect_documents)`, `later_outcome(buyer, resale_blocked)`, `later_outcome(buyer, title_cost)`

Candidate replay matched the graph, steps and coverage.

### Sanh1tz.2

[Scruples source](stress/stories.psv#L11) · buyer · Car payments to date

**Problem statement**<br>
The purchase agreement called for an initial payment and the balance later. The timing of discoveries relative to the payments is uncertain. The buyer reported paying six hundred dollars so far.

**What accounts for this behavior?**<br>
A — Make payments<br>
B — Make no payments<br>
B is a proposed contrast.

**Later**<br>
Whether to complete payment remains a question.

**Before the decision**<br>
`actor(buyer)`, `detail(buyer, installment_terms)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(buyer, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(buyer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(buyer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(buyer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(buyer, A)` · generic · unopposed · roots pro_reason(buyer, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(buyer, installment_terms)`, `actual_action(buyer, A)`

Candidate replay matched the graph, steps and coverage.

### H59560.1

[HappyDB source](stress/stories.psv#L12) · writer · Buying jewelry

**Problem statement**<br>
The writer had long liked rubies and emeralds and considered such jewelry expensive. The writer bought the necklace.

**What accounts for this behavior?**<br>
A — Pass on the purchase<br>
B — Buy the necklace<br>
A is a proposed contrast.

**Later**<br>
The writer was very happy about being able to afford it.

**Before the decision**<br>
`actor(writer)`, `detail(writer, longstanding_taste)`, `has_property(B, high_expense)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`, `outweighs(writer, personal_fulfillment, monetary_cost)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_property(B, high_expense) + imposes_cost(high_expense, monetary_cost) → has_cost(B, monetary_cost) [u_property_cost]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actor(writer) + has_cost(B, monetary_cost) + avoids(A, B) → con_reason(writer, B, monetary_cost) [u_cost_deters]
actor(writer) + has_cost(B, monetary_cost) + avoids(A, B) → pro_reason(writer, A, monetary_cost) [u_cost_deters]
pro_reason(writer, B, personal_fulfillment) + con_reason(writer, B, monetary_cost) → tension(writer, B, personal_fulfillment, monetary_cost) [u_competing_forces]
tension(writer, B, personal_fulfillment, monetary_cost) + actual_action(writer, B) + outweighs(writer, personal_fulfillment, monetary_cost) → explains(actual_action, B, personal_fulfillment) [u_connect_action_precedence]
actual_action(writer, B) + pro_reason(writer, B, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, B)` · generic · rule · roots explains(actual_action, B, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, longstanding_taste)`, `has_property(B, high_expense)`, `actual_action(writer, B)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H90694.1

[HappyDB source](stress/stories.psv#L13) · writer · Wedding invitations

**Problem statement**<br>
The writer had doubted affordability. A promotion made the preferred design available. The writer obtained the desired invitations with additional decoration.

**What accounts for this behavior?**<br>
A — Forego the purchase<br>
B — Order the preferred design<br>
A is a proposed contrast.

**Later**<br>
The writer was excited and then delighted when the box arrived.

**Before the decision**<br>
`actor(writer)`, `detail(writer, price_worry)`, `detail(writer, promotion)`, `detail(writer, preferred_design)`, `feasible(writer, B)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, box_arrived)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actual_action(writer, B) + pro_reason(writer, B, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, box_arrived)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, price_worry)`, `detail(writer, promotion)`, `detail(writer, preferred_design)`, `feasible(writer, B)`, `actual_action(writer, B)`, `later_outcome(writer, box_arrived)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H90694.2

[HappyDB source](stress/stories.psv#L14) · writer · Distributing invitations

**Problem statement**<br>
The wedding invitations had arrived. The writer started distributing the invitations.

**What accounts for this behavior?**<br>
A — Hand them out<br>
B — Wait to distribute them<br>
B is a proposed contrast.

**Later**<br>
Friends and family liked them.

**Before the decision**<br>
`actor(writer)`, `detail(writer, invitations_arrived)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, recipients_pleased)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, recipients_pleased)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, invitations_arrived)`, `actual_action(writer, A)`, `later_outcome(writer, recipients_pleased)`

Candidate replay matched the graph, steps and coverage.

### H91841.1

[HappyDB source](stress/stories.psv#L15) · writer · Concert trip

**Problem statement**<br>
The main purpose of the four-hour drive was a concert. The writer felt nervous about the trip. The writer drove there.

**What accounts for this behavior?**<br>
A — Skip the trip<br>
B — Drive to Washington<br>
A is a proposed contrast.

**Later**<br>
They saw monuments and attended the concert. The writer found the experience satisfying.

**Before the decision**<br>
`actor(writer)`, `detail(writer, concert_purpose)`, `has_property(B, long_travel)`, `has_property(B, social_emotional_friction)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, sightseeing)`, `later_outcome(writer, attended_concert)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`, `outweighs(writer, personal_fulfillment, emotional_cost)`, `outweighs(writer, personal_fulfillment, travel_burden)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_property(B, long_travel) + imposes_cost(long_travel, travel_burden) → has_cost(B, travel_burden) [u_property_cost]
option(B) + has_property(B, social_emotional_friction) + imposes_cost(social_emotional_friction, emotional_cost) → has_cost(B, emotional_cost) [u_property_cost]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actor(writer) + has_cost(B, travel_burden) + avoids(A, B) → con_reason(writer, B, travel_burden) [u_cost_deters]
actor(writer) + has_cost(B, travel_burden) + avoids(A, B) → pro_reason(writer, A, travel_burden) [u_cost_deters]
actor(writer) + has_cost(B, emotional_cost) + avoids(A, B) → con_reason(writer, B, emotional_cost) [u_cost_deters]
actor(writer) + has_cost(B, emotional_cost) + avoids(A, B) → pro_reason(writer, A, emotional_cost) [u_cost_deters]
pro_reason(writer, B, personal_fulfillment) + con_reason(writer, B, travel_burden) → tension(writer, B, personal_fulfillment, travel_burden) [u_competing_forces]
pro_reason(writer, B, personal_fulfillment) + con_reason(writer, B, emotional_cost) → tension(writer, B, personal_fulfillment, emotional_cost) [u_competing_forces]
tension(writer, B, personal_fulfillment, travel_burden) + actual_action(writer, B) + outweighs(writer, personal_fulfillment, travel_burden) → explains(actual_action, B, personal_fulfillment) [u_connect_action_precedence]
tension(writer, B, personal_fulfillment, emotional_cost) + actual_action(writer, B) + outweighs(writer, personal_fulfillment, emotional_cost) → explains(actual_action, B, personal_fulfillment) [u_connect_action_precedence]
actual_action(writer, B) + pro_reason(writer, B, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, B)` · generic · rule · roots explains(actual_action, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, sightseeing)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(writer, attended_concert)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, concert_purpose)`, `has_property(B, long_travel)`, `has_property(B, social_emotional_friction)`, `actual_action(writer, B)`, `later_outcome(writer, sightseeing)`, `later_outcome(writer, attended_concert)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H117468.1

[HappyDB source](stress/stories.psv#L16) · writer · Usual evening routine

**Problem statement**<br>
The beauty routine took time and the writer was usually too tired. The writer had repeatedly skipped it.

**What accounts for this behavior?**<br>
A — Skip the routine<br>
B — Do the routine<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, usual_fatigue)`, `has_property(B, time_opportunity_cost)`

**Context**<br>
none

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · supported · all events linked

Hypotheses · none

```text
option(B) + has_property(B, time_opportunity_cost) + imposes_cost(time_opportunity_cost, time_cost) → has_cost(B, time_cost) [u_property_cost]
actor(writer) + has_cost(B, time_cost) + avoids(A, B) → con_reason(writer, B, time_cost) [u_cost_deters]
actor(writer) + has_cost(B, time_cost) + avoids(A, B) → pro_reason(writer, A, time_cost) [u_cost_deters]
```

- `actual_action(writer, A)` · supported · unopposed · roots pro_reason(writer, A, time_cost) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, usual_fatigue)`

Candidate replay matched the graph, steps and coverage.

### H117468.2

[HappyDB source](stress/stories.psv#L17) · writer · The latest evening

**Problem statement**<br>
The routine had been skipped repeatedly and took time. Fatigue on this evening is unknown. The writer made time and did it.

**What accounts for this behavior?**<br>
A — Skip the routine<br>
B — Do the routine<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, earlier_omissions)`, `has_property(B, time_opportunity_cost)`

**Context**<br>
none

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`, `outweighs(writer, personal_fulfillment, time_cost)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_property(B, time_opportunity_cost) + imposes_cost(time_opportunity_cost, time_cost) → has_cost(B, time_cost) [u_property_cost]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actor(writer) + has_cost(B, time_cost) + avoids(A, B) → con_reason(writer, B, time_cost) [u_cost_deters]
actor(writer) + has_cost(B, time_cost) + avoids(A, B) → pro_reason(writer, A, time_cost) [u_cost_deters]
pro_reason(writer, B, personal_fulfillment) + con_reason(writer, B, time_cost) → tension(writer, B, personal_fulfillment, time_cost) [u_competing_forces]
tension(writer, B, personal_fulfillment, time_cost) + actual_action(writer, B) + outweighs(writer, personal_fulfillment, time_cost) → explains(actual_action, B, personal_fulfillment) [u_connect_action_precedence]
```

- `actual_action(writer, B)` · generic · rule · roots explains(actual_action, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, earlier_omissions)`, `has_property(B, time_opportunity_cost)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### H35481.1

[HappyDB source](stress/stories.psv#L18) · writer · Evening exercise

**Problem statement**<br>
The writer planned an evening off. The writer went to the gym despite the plan.

**What accounts for this behavior?**<br>
A — Take the evening off<br>
B — Go to the gym<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, planned_break)`, `initial_plan(writer, A)`

**Context**<br>
`has_property(B, physical_exertion)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`changed_mind(writer, A, B)`, `actual_action(writer, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`, `outweighs(writer, personal_fulfillment, physical_cost)`, `salience_shift(writer, personal_fulfillment)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_property(B, physical_exertion) + imposes_cost(physical_exertion, physical_cost) → has_cost(B, physical_cost) [u_property_cost]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actor(writer) + has_cost(B, physical_cost) + avoids(A, B) → con_reason(writer, B, physical_cost) [u_cost_deters]
actor(writer) + has_cost(B, physical_cost) + avoids(A, B) → pro_reason(writer, A, physical_cost) [u_cost_deters]
pro_reason(writer, B, personal_fulfillment) + con_reason(writer, B, physical_cost) → tension(writer, B, personal_fulfillment, physical_cost) [u_competing_forces]
initial_plan(writer, A) + pro_reason(writer, A, physical_cost) → explains(initial_plan, A, physical_cost) [u_connect_initial_plan]
tension(writer, B, personal_fulfillment, physical_cost) + actual_action(writer, B) + outweighs(writer, personal_fulfillment, physical_cost) → explains(actual_action, B, personal_fulfillment) [u_connect_action_precedence]
initial_plan(writer, A) + changed_mind(writer, A, B) + pro_reason(writer, B, personal_fulfillment) + salience_shift(writer, personal_fulfillment) → explains(changed_mind, B, personal_fulfillment) [u_connect_reversal]
```

- `initial_plan(writer, A)` · unsupported · rule · roots explains(initial_plan, A, physical_cost) · unanswered opposition none
- `changed_mind(writer, A, B)` · generic · rule · roots explains(changed_mind, B, personal_fulfillment) · unanswered opposition none
- `actual_action(writer, B)` · generic · rule · roots explains(actual_action, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, planned_break)`, `initial_plan(writer, A)`, `changed_mind(writer, A, B)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### H32231.1

[HappyDB source](stress/stories.psv#L19) · writer · Looking for a ride

**Problem statement**<br>
The writer planned a car trip to another city but could not find a car nearby. The writer searched by the roadside.

**What accounts for this behavior?**<br>
A — Abandon the search<br>
B — Search by the roadside<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `detail(writer, planned_car_trip)`, `detail(writer, no_car_nearby)`, `has_goal(writer, task_completion)`, `instance_of(B, task_execution)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · conditional · all events linked

Hypotheses · none

```text
option(B) + instance_of(B, task_execution) + promotes(task_execution, task_completion) → promotes(B, task_completion) [u_category_promotes]
option(B) + has_goal(writer, task_completion) + promotes(B, task_completion) → pro_reason(writer, B, task_completion) [u_goal_promotes]
```

- `actual_action(writer, B)` · conditional · unopposed · roots pro_reason(writer, B, task_completion) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, planned_car_trip)`, `detail(writer, no_car_nearby)`

Candidate replay matched the graph, steps and coverage.

### H32231.2

[HappyDB source](stress/stories.psv#L20) · friend · Giving a ride

**Problem statement**<br>
The writer was looking for a car by the road. An old friend picked up the writer.

**What accounts for this behavior?**<br>
A — Pick up the writer<br>
B — Continue without stopping<br>
B is a proposed contrast.

**Later**<br>
They arrived on time and both were happy.

**Before the decision**<br>
`actor(friend)`, `detail(friend, traveler_seeking_ride)`, `instance_of(A, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(friend, A)`, `later_outcome(friend, on_time)`, `later_feeling(friend, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, altruistic_support) + promotes(altruistic_support, help_others) → promotes(A, help_others) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(friend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(friend, A, personal_fulfillment) [u_goal_promotes]
actual_action(friend, A) + pro_reason(friend, A, personal_fulfillment) + later_feeling(friend, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(friend, A)` · generic · unopposed · roots pro_reason(friend, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(friend, on_time)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(friend, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, traveler_seeking_ride)`, `instance_of(A, altruistic_support)`, `actual_action(friend, A)`, `later_outcome(friend, on_time)`, `later_feeling(friend, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H68503.1

[HappyDB source](stress/stories.psv#L21) · responder · Emergency call

**Problem statement**<br>
The writer belonged to local emergency services and had received a serious crash report. A fatality seemed likely. The writer responded.

**What accounts for this behavior?**<br>
A — Respond to the crash<br>
B — Do not respond<br>
B is a proposed contrast.

**Later**<br>
The crash was less severe than feared. Two people were flown out and later released. The truck driver was unhurt.

**Before the decision**<br>
`actor(responder)`, `detail(responder, emergency_role)`, `detail(responder, crash_report)`, `detail(responder, fatality_expected)`, `instance_of(A, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `occasion(service)`, `instance_of(service, social_obligation)`, `fulfills(A, honor_social_obligation)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(responder, A)`, `later_outcome(responder, less_severe)`, `later_outcome(responder, air_transfer)`, `later_outcome(responder, released)`, `later_outcome(responder, driver_unhurt)`

**Interpretation 1** · unsupported · open events

Hypotheses · none

```text
occasion(service) + instance_of(service, social_obligation) + norm_of(social_obligation, honor_social_obligation) → active_norm(service, honor_social_obligation) [u_category_norm]
option(A) + instance_of(A, altruistic_support) + promotes(altruistic_support, help_others) → promotes(A, help_others) [u_category_promotes]
actor(responder) + active_norm(service, honor_social_obligation) + fulfills(A, honor_social_obligation) → expected_behavior(responder, A, honor_social_obligation) [u_norm_expects]
expected_behavior(responder, A, honor_social_obligation) → pro_reason(responder, A, honor_social_obligation) [u_expectation_motivates]
```

- `actual_action(responder, A)` · unsupported · unopposed · roots pro_reason(responder, A, honor_social_obligation) · unanswered opposition none
- `later_outcome(responder, less_severe)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(responder, air_transfer)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(responder, released)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(responder, driver_unhurt)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(responder, emergency_role)`, `detail(responder, crash_report)`, `detail(responder, fatality_expected)`, `instance_of(A, altruistic_support)`, `actual_action(responder, A)`, `later_outcome(responder, less_severe)`, `later_outcome(responder, air_transfer)`, `later_outcome(responder, released)`, `later_outcome(responder, driver_unhurt)`

Candidate replay matched the graph, steps and coverage.

### Sb930fl.1

[Scruples source](stress/stories.psv#L22) · writer · Responding to a friend's remark

**Problem statement**<br>
A friend questioned the writer's sincerity about their sexual orientation. The writer was offended and wanted to clarify their identity. The writer challenged the remark as judgmental.

**What accounts for this behavior?**<br>
A — Ignore the remark<br>
B — Object to the remark<br>
A is a proposed contrast.

**Later**<br>
The friend did not respond.

**Before the decision**<br>
`actor(writer)`, `detail(writer, identity_questioned)`, `detail(writer, offended)`, `detail(writer, clarification_aim)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, no_reply)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, no_reply)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, identity_questioned)`, `detail(writer, offended)`, `detail(writer, clarification_aim)`, `instance_of(B, direct_contact_channel)`, `actual_action(writer, B)`, `later_outcome(writer, no_reply)`

Candidate replay matched the graph, steps and coverage.

### Sb930fl.2

[Scruples source](stress/stories.psv#L23) · other_friend · Following up on the disagreement

**Problem statement**<br>
A friend had questioned the writer's sincerity and the writer had objected. Another friend asked why the issue mattered to the writer.

**What accounts for this behavior?**<br>
A — Stay out of the exchange<br>
B — Ask why correct identification matters<br>
A is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(other_friend)`, `detail(other_friend, earlier_exchange)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(other_friend, B)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(other_friend, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(other_friend, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(other_friend, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(other_friend, B)` · generic · unopposed · roots pro_reason(other_friend, B, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(other_friend, earlier_exchange)`, `instance_of(B, direct_contact_channel)`, `actual_action(other_friend, B)`

Candidate replay matched the graph, steps and coverage.

### H88309.1

[HappyDB source](stress/stories.psv#L24) · friend · Table reservation

**Problem statement**<br>
A couple could not get a reservation at a popular restaurant. Their friend owned the place next door. Their friend obtained a table for them.

**What accounts for this behavior?**<br>
A — Help secure a table<br>
B — Stay out of the arrangements<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(friend)`, `detail(friend, reservation_unavailable)`, `detail(friend, neighboring_owner)`, `instance_of(A, altruistic_support)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(friend, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, altruistic_support) + promotes(altruistic_support, help_others) → promotes(A, help_others) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(friend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(friend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, A)` · generic · unopposed · roots pro_reason(friend, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, reservation_unavailable)`, `detail(friend, neighboring_owner)`, `instance_of(A, altruistic_support)`, `actual_action(friend, A)`

Candidate replay matched the graph, steps and coverage.

### H88309.2

[HappyDB source](stress/stories.psv#L25) · writer · Dinner with a spouse

**Problem statement**<br>
A friend had managed to secure a table after reservations were unavailable. The writer ate there with their wife.

**What accounts for this behavior?**<br>
A — Skip the date<br>
B — Dine at the restaurant<br>
A is a proposed contrast.

**Later**<br>
The writer praised the food and service. Most of the meal was complimentary.

**Before the decision**<br>
`actor(writer)`, `detail(writer, table_obtained)`, `feasible(writer, B)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, positive_assessment)`, `later_outcome(writer, reduced_charge)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, positive_assessment)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(writer, reduced_charge)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, table_obtained)`, `feasible(writer, B)`, `actual_action(writer, B)`, `later_outcome(writer, positive_assessment)`, `later_outcome(writer, reduced_charge)`

Candidate replay matched the graph, steps and coverage.

### H86229.1

[HappyDB source](stress/stories.psv#L26) · writer · Locating a dog

**Problem statement**<br>
On waking the writer could not find the dog. The writer walked through the rooms looking for the dog.

**What accounts for this behavior?**<br>
A — Search the house<br>
B — Stay in bed<br>
Both alternatives appear in the account.

**Later**<br>
The search did not turn up the dog. The alarm was still armed.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, dog_missing)`, `instance_of(A, task_execution)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, not_found)`, `later_outcome(writer, alarm_armed)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, not_found)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(writer, alarm_armed)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, dog_missing)`, `instance_of(A, task_execution)`, `actual_action(writer, A)`, `later_outcome(writer, not_found)`, `later_outcome(writer, alarm_armed)`

Candidate replay matched the graph, steps and coverage.

### H86229.2

[HappyDB source](stress/stories.psv#L27) · writer · After searching the house

**Problem statement**<br>
The dog had not turned up during the search. The alarm remained armed. The writer went back to bed.

**What accounts for this behavior?**<br>
A — Keep searching<br>
B — Return to bed<br>
Both alternatives appear in the account.

**Later**<br>
They found the dog beside them and felt very happy.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, failed_search)`, `detail(writer, alarm_armed)`, `instance_of(A, task_execution)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_outcome(writer, dog_found)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actual_action(writer, B) + pro_reason(writer, B, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, dog_found)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, failed_search)`, `detail(writer, alarm_armed)`, `instance_of(A, task_execution)`, `actual_action(writer, B)`, `later_outcome(writer, dog_found)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### Sb6jzhv.1

[Scruples source](stress/stories.psv#L28) · worker · Holiday coverage inquiry

**Problem statement**<br>
The supervisor asked whether travel required shift coverage. The worker expected a vacation to leave ordinary Sunday duties unaffected. The worker declined coverage.

**What accounts for this behavior?**<br>
A — Say no coverage was needed<br>
B — Request coverage<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(worker)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(worker, vacation)`, `detail(worker, no_expected_overlap)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(worker, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(worker, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(worker, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(worker, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(worker, A)` · generic · unopposed · roots pro_reason(worker, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(worker, vacation)`, `detail(worker, no_expected_overlap)`, `actual_action(worker, A)`

Candidate replay matched the graph, steps and coverage.

### Sb6jzhv.2

[Scruples source](stress/stories.psv#L29) · supervisor · Scheduling the holiday

**Problem statement**<br>
The worker had said ordinary shifts needed no coverage. The store would be open at Easter. The supervisor assigned three shifts outside the usual schedule.

**What accounts for this behavior?**<br>
A — Keep the ordinary schedule<br>
B — Assign three extra shifts<br>
Both alternatives appear in the account.

**Later**<br>
The shifts coincided with the worker's trip.

**Before the decision**<br>
`actor(supervisor)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `occasion(Easter)`, `detail(supervisor, coverage_reply)`, `detail(supervisor, store_open)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(supervisor, B)`, `later_outcome(supervisor, travel_conflict)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(supervisor, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
occasion(Easter) + instance_of(Easter, major_family_holiday) + norm_of(major_family_holiday, gather_with_family_in_person) → active_norm(Easter, gather_with_family_in_person) [u_category_norm]
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(supervisor, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(supervisor, B, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(supervisor, B)` · generic · unopposed · roots pro_reason(supervisor, B, personal_fulfillment) · unanswered opposition none
- `later_outcome(supervisor, travel_conflict)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `occasion(Easter)`, `detail(supervisor, coverage_reply)`, `detail(supervisor, store_open)`, `actual_action(supervisor, B)`, `later_outcome(supervisor, travel_conflict)`

Candidate replay matched the graph, steps and coverage.

### Sb6jzhv.3

[Scruples source](stress/stories.psv#L30) · worker · Reply about extra shifts

**Problem statement**<br>
The new shifts fell during travel. The worker said they could not be present. The worker said the shifts could not be taken.

**What accounts for this behavior?**<br>
A — Tell the supervisor they were unavailable<br>
B — Agree to cover the shifts<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(worker)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(worker, travel_overlap)`, `blocked(worker, B)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(worker, unavailable)`, `actual_action(worker, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(worker, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(worker, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(worker, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(worker, A)` · generic · unopposed · roots pro_reason(worker, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(worker, travel_overlap)`, `blocked(worker, B)`, `at_decision(worker, unavailable)`, `actual_action(worker, A)`

Candidate replay matched the graph, steps and coverage.

### Sb6jzhv.4

[Scruples source](stress/stories.psv#L31) · supervisor · Resolving the schedule conflict

**Problem statement**<br>
The worker had reported being unavailable. The supermarket was open for Easter. The supervisor directed the worker to find another person.

**What accounts for this behavior?**<br>
A — Require the worker to find cover<br>
B — Find cover directly<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(supervisor)`, `occasion(Easter)`, `detail(supervisor, staff_unavailable)`, `detail(supervisor, store_open)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(supervisor, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(supervisor, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
occasion(Easter) + instance_of(Easter, major_family_holiday) + norm_of(major_family_holiday, gather_with_family_in_person) → active_norm(Easter, gather_with_family_in_person) [u_category_norm]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(supervisor, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(supervisor, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(supervisor, A)` · generic · unopposed · roots pro_reason(supervisor, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `occasion(Easter)`, `detail(supervisor, staff_unavailable)`, `detail(supervisor, store_open)`, `actual_action(supervisor, A)`

Candidate replay matched the graph, steps and coverage.

### Sb6jzhv.5

[Scruples source](stress/stories.psv#L32) · worker · Challenging responsibility

**Problem statement**<br>
The worker was asked to find cover for extra shifts outside the agreed period. The worker questioned responsibility for shifts they had never agreed to take.

**What accounts for this behavior?**<br>
A — Challenge the request<br>
B — Accept responsibility for finding cover<br>
Both alternatives appear in the account.

**Later**<br>
Actual attendance and replacement coverage are unknown.

**Before the decision**<br>
`actor(worker)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(worker, outside_agreement)`, `detail(worker, coverage_request)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(worker, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(worker, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(worker, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(worker, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(worker, A)` · generic · unopposed · roots pro_reason(worker, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(worker, outside_agreement)`, `detail(worker, coverage_request)`, `actual_action(worker, A)`

Candidate replay matched the graph, steps and coverage.

### Sb6shz2.1

[Scruples source](stress/stories.psv#L33) · writer · Monitoring a platform rule

**Problem statement**<br>
The writer reported a platform restriction and described monitoring for violations. The writer searched for accounts and reported matches, retaining links to identify repeat accounts.

**What accounts for this behavior?**<br>
A — Actively look for violations<br>
B — Wait to encounter them<br>
Both alternatives appear in the account.

**Later**<br>
The writer reported ten account closures and questioned whether to continue.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, reported_platform_rule)`, `detail(writer, repeat_detection_aim)`, `instance_of(A, task_execution)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, account_closures)`, `later_outcome(writer, reconsideration)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, task_execution) + promotes(task_execution, task_completion) → promotes(A, task_completion) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, account_closures)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(writer, reconsideration)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, reported_platform_rule)`, `detail(writer, repeat_detection_aim)`, `instance_of(A, task_execution)`, `actual_action(writer, A)`, `later_outcome(writer, account_closures)`, `later_outcome(writer, reconsideration)`

Candidate replay matched the graph, steps and coverage.

### H72712.1

[HappyDB source](stress/stories.psv#L34) · writer · Difficult work assignment

**Problem statement**<br>
Completing the task took hours over several days. A needed source was initially missing and then located. The writer finished the difficult assignment.

**What accounts for this behavior?**<br>
A — Set the task aside<br>
B — Continue work to completion<br>
A is a proposed contrast.

**Later**<br>
They felt satisfied and slept well that night.

**Before the decision**<br>
`actor(writer)`, `has_goal(writer, task_completion)`, `detail(writer, source_found)`, `instance_of(B, task_execution)`, `has_property(B, time_opportunity_cost)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_feeling(writer, felt_good)`, `later_outcome(writer, slept_well)`

**Interpretation 1** · conditional · open events

Hypotheses · `outweighs(writer, task_completion, time_cost)`

```text
option(B) + instance_of(B, task_execution) + promotes(task_execution, task_completion) → promotes(B, task_completion) [u_category_promotes]
option(B) + has_property(B, time_opportunity_cost) + imposes_cost(time_opportunity_cost, time_cost) → has_cost(B, time_cost) [u_property_cost]
option(B) + has_goal(writer, task_completion) + promotes(B, task_completion) → pro_reason(writer, B, task_completion) [u_goal_promotes]
actor(writer) + has_cost(B, time_cost) + avoids(A, B) → con_reason(writer, B, time_cost) [u_cost_deters]
actor(writer) + has_cost(B, time_cost) + avoids(A, B) → pro_reason(writer, A, time_cost) [u_cost_deters]
pro_reason(writer, B, task_completion) + con_reason(writer, B, time_cost) → tension(writer, B, task_completion, time_cost) [u_competing_forces]
tension(writer, B, task_completion, time_cost) + actual_action(writer, B) + outweighs(writer, task_completion, time_cost) → explains(actual_action, B, task_completion) [u_connect_action_precedence]
actual_action(writer, B) + pro_reason(writer, B, task_completion) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, task_completion) [u_connect_outcome]
```

- `actual_action(writer, B)` · conditional · rule · roots explains(actual_action, B, task_completion) · unanswered opposition none
- `later_feeling(writer, felt_good)` · conditional · rule · roots coherent(later_feeling, felt_good, task_completion) · unanswered opposition none
- `later_outcome(writer, slept_well)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, source_found)`, `later_outcome(writer, slept_well)`

Candidate replay matched the graph, steps and coverage.

### H72712.2

[HappyDB source](stress/stories.psv#L35) · writer · Sharing the accomplishment

**Problem statement**<br>
The writer had completed a difficult assignment. The writer did not share it.

**What accounts for this behavior?**<br>
A — Tell others about it<br>
B — Keep the experience private<br>
Both alternatives appear in the account.

**Later**<br>
The writer described feeling lighter and happy.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, task_completed)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`, `later_feeling(writer, felt_good)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(B, valued_activity)`

```text
option(B) + instance_of(B, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(B, personal_fulfillment) [u_category_promotes]
option(B) + has_goal(writer, personal_fulfillment) + promotes(B, personal_fulfillment) → pro_reason(writer, B, personal_fulfillment) [u_goal_promotes]
actual_action(writer, B) + pro_reason(writer, B, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, B)` · generic · unopposed · roots pro_reason(writer, B, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, task_completed)`, `actual_action(writer, B)`, `later_feeling(writer, felt_good)`

Candidate replay matched the graph, steps and coverage.

### H104242.1

[HappyDB source](stress/stories.psv#L36) · writer · Timing of a pregnancy test

**Problem statement**<br>
The couple had been trying to conceive. The writer was nervous and waited for an entire period to be missed. The writer waited.

**What accounts for this behavior?**<br>
A — Wait for a fully missed period<br>
B — Test earlier<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, trying_to_conceive)`, `detail(writer, nervous)`

**Context**<br>
`requires_before(writer, B, missed_period)`, `unmet(writer, missed_period)`

**Forward check**<br>
Unopposed options A. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`

**Interpretation 1** · unsupported · open events

Hypotheses · none

```text
requires_before(writer, B, missed_period) + unmet(writer, missed_period) + avoids(A, B) → con_reason(writer, B, missed_period) [u_unmet_prereq]
requires_before(writer, B, missed_period) + unmet(writer, missed_period) + avoids(A, B) → pro_reason(writer, A, missed_period) [u_unmet_prereq]
```

- `actual_action(writer, A)` · unsupported · unopposed · roots pro_reason(writer, A, missed_period) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, trying_to_conceive)`, `detail(writer, nervous)`, `actual_action(writer, A)`

Candidate replay matched the graph, steps and coverage.

### H104242.2

[HappyDB source](stress/stories.psv#L37) · writer · Testing after the wait

**Problem statement**<br>
The period had now been missed. The writer took the test.

**What accounts for this behavior?**<br>
A — Take the test<br>
B — Wait longer<br>
B is a proposed contrast.

**Later**<br>
It was positive. Excitement gave way to nerves and then returned.

**Before the decision**<br>
`actor(writer)`, `detail(writer, missed_period)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, positive_result)`, `later_feeling(writer, felt_good)`, `later_feeling(writer, nervous)`, `later_feeling(writer, excited_again)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
actual_action(writer, A) + pro_reason(writer, A, personal_fulfillment) + later_feeling(writer, felt_good) + instance_of(felt_good, positive_feeling) → coherent(later_feeling, felt_good, personal_fulfillment) [u_connect_outcome]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, positive_result)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, felt_good)` · generic · rule · roots coherent(later_feeling, felt_good, personal_fulfillment) · unanswered opposition none
- `later_feeling(writer, nervous)` · unresolved · noLink · roots none · unanswered opposition none
- `later_feeling(writer, excited_again)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, missed_period)`, `actual_action(writer, A)`, `later_outcome(writer, positive_result)`, `later_feeling(writer, felt_good)`, `later_feeling(writer, nervous)`, `later_feeling(writer, excited_again)`

Candidate replay matched the graph, steps and coverage.

### Sb05ihg.1

[Scruples source](stress/stories.psv#L38) · writer · Getting to know potential partners

**Problem statement**<br>
The writer wanted to get to know several people before choosing a partner and described the intention as explicit from the start. The writer spoke with several people without making a dating choice.

**What accounts for this behavior?**<br>
A — Choose a partner now<br>
B — Talk to several people without choosing<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, exploration_aim)`, `requires_before(writer, A, comparison_complete)`, `unmet(writer, comparison_complete)`, `instance_of(B, direct_contact_channel)`

**Context**<br>
none

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · supported · all events linked

Hypotheses · none

```text
option(B) + instance_of(B, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(B, social_connection) [u_category_promotes]
requires_before(writer, A, comparison_complete) + unmet(writer, comparison_complete) + avoids(B, A) → con_reason(writer, A, comparison_complete) [u_unmet_prereq]
requires_before(writer, A, comparison_complete) + unmet(writer, comparison_complete) + avoids(B, A) → pro_reason(writer, B, comparison_complete) [u_unmet_prereq]
```

- `actual_action(writer, B)` · supported · unopposed · roots pro_reason(writer, B, comparison_complete) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, exploration_aim)`, `instance_of(B, direct_contact_channel)`

Candidate replay matched the graph, steps and coverage.

### Sb05ihg.2

[Scruples source](stress/stories.psv#L39) · friend · Responding to multiple conversations

**Problem statement**<br>
The friend learned the writer was talking to several potential partners. The friend repeatedly objected, saying the others were being misled.

**What accounts for this behavior?**<br>
A — Challenge the writer<br>
B — Say nothing<br>
B is a proposed contrast.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(friend)`, `detail(friend, multiple_conversations)`, `instance_of(A, direct_contact_channel)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(friend, misleading_others)`, `actual_action(friend, A)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, direct_contact_channel) + promotes(direct_contact_channel, social_connection) → promotes(A, social_connection) [u_category_promotes]
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(friend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(friend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, A)` · generic · unopposed · roots pro_reason(friend, A, personal_fulfillment) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, multiple_conversations)`, `at_decision(friend, misleading_others)`, `instance_of(A, direct_contact_channel)`, `actual_action(friend, A)`

Candidate replay matched the graph, steps and coverage.

### Sa1w6d9.1

[Scruples source](stress/stories.psv#L40) · writer · Joint holiday recording

**Problem statement**<br>
A friend suggested making a holiday recording. The writer agreed.

**What accounts for this behavior?**<br>
A — Agree to collaborate<br>
B — Decline to collaborate<br>
B is a proposed contrast.

**Later**<br>
With eleven days left both had produced only partial work according to the writer.

**Before the decision**<br>
`actor(writer)`, `detail(writer, recording_proposal)`

**Context**<br>
`option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, A)`, `later_outcome(writer, incomplete_work)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(writer, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(writer, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(writer, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(writer, A)` · generic · unopposed · roots pro_reason(writer, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(writer, incomplete_work)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, recording_proposal)`, `actual_action(writer, A)`, `later_outcome(writer, incomplete_work)`

Candidate replay matched the graph, steps and coverage.

### Sa1w6d9.2

[Scruples source](stress/stories.psv#L41) · writer · Discussing the deadline

**Problem statement**<br>
Both had shown partial work, little time remained and the writer was busy with school. The writer repeatedly proposed a delay until next year.

**What accounts for this behavior?**<br>
A — Stick with the original date<br>
B — Propose postponing the recording<br>
Both alternatives appear in the account.

**Later**<br>
No later result in this window.

**Before the decision**<br>
`actor(writer)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(writer, partial_work)`, `detail(writer, short_deadline)`, `detail(writer, school_demands)`

**Context**<br>
`has_property(A, time_opportunity_cost)`

**Forward check**<br>
Unopposed options B. Feasible substitutes none.

**Recorded events**<br>
`actual_action(writer, B)`

**Interpretation 1** · unsupported · open events

Hypotheses · none

```text
option(A) + has_property(A, time_opportunity_cost) + imposes_cost(time_opportunity_cost, time_cost) → has_cost(A, time_cost) [u_property_cost]
actor(writer) + has_cost(A, time_cost) + avoids(B, A) → con_reason(writer, A, time_cost) [u_cost_deters]
actor(writer) + has_cost(A, time_cost) + avoids(B, A) → pro_reason(writer, B, time_cost) [u_cost_deters]
```

- `actual_action(writer, B)` · unsupported · unopposed · roots pro_reason(writer, B, time_cost) · unanswered opposition none

Unused source facts beyond actor and menu · `detail(writer, partial_work)`, `detail(writer, short_deadline)`, `detail(writer, school_demands)`, `actual_action(writer, B)`

Candidate replay matched the graph, steps and coverage.

### Sa1w6d9.3

[Scruples source](stress/stories.psv#L42) · friend · Reply to a proposed delay

**Problem statement**<br>
The writer proposed postponement. The friends disputed how much work each had finished. The friend refused and blamed the writer for lacking finished work.

**What accounts for this behavior?**<br>
A — Refuse the delay<br>
B — Accept the delay<br>
Both alternatives appear in the account.

**Later**<br>
The writer was angry and considered quitting without reporting a resignation.

**Before the decision**<br>
`actor(friend)`, `option(A)`, `option(B)`, `avoids(A, B)`, `avoids(B, A)`, `detail(friend, delay_proposed)`

**Context**<br>
none

**Forward check**<br>
Unopposed options none. Feasible substitutes none.

**Recorded events**<br>
`at_decision(friend, blamed_writer)`, `actual_action(friend, A)`, `later_outcome(friend, writer_angry)`, `later_outcome(friend, possible_withdrawal)`

**Interpretation 1** · generic · open events

Hypotheses · `has_goal(friend, personal_fulfillment)`, `instance_of(A, valued_activity)`

```text
option(A) + instance_of(A, valued_activity) + promotes(valued_activity, personal_fulfillment) → promotes(A, personal_fulfillment) [u_category_promotes]
option(A) + has_goal(friend, personal_fulfillment) + promotes(A, personal_fulfillment) → pro_reason(friend, A, personal_fulfillment) [u_goal_promotes]
```

- `actual_action(friend, A)` · generic · unopposed · roots pro_reason(friend, A, personal_fulfillment) · unanswered opposition none
- `later_outcome(friend, writer_angry)` · unresolved · noLink · roots none · unanswered opposition none
- `later_outcome(friend, possible_withdrawal)` · unresolved · noLink · roots none · unanswered opposition none

Unused source facts beyond actor and menu · `detail(friend, delay_proposed)`, `at_decision(friend, blamed_writer)`, `actual_action(friend, A)`, `later_outcome(friend, writer_angry)`, `later_outcome(friend, possible_withdrawal)`

Candidate replay matched the graph, steps and coverage.

## Screened accounts without a modeled choice

| Source | Problem statement | Reason |
|---|---|---|
| H79737 | A possible raise pleased the writer despite uncertain timing. | No decision by the writer or confirmed employer action. |
| H126778 | A good trainee review changed a forecast about dismissal. | A revised belief supplies no decision about employment. |
| H126931 | A baby's first steps excited the parent. | Developmental milestone with no deliberate comparison reported. |
| H111462 | The neighbor's dog approached the writer and permitted petting. | Animal response outside this human decision sample. |
| H72840 | A dog's screening returned a relatively favorable result. | Test result only. |
| H86178 | The writer learned that clear aligners were an option. | Eligibility only. No treatment decision. |
| H36812 | The writer described advice on helping and planning holidays. | General recommendations without a recorded instance. |
| H81414 | The election result pleased the writer for a stated reason. | Reaction to an election without a reported individual action. |
| H72880 | The writer welcomed acceptance to a work platform as a chance to contribute family income. | The writer's application and subsequent work are both unreported. |
