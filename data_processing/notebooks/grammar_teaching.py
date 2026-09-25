"""Authored explanations and study questions, separate from DSL execution semantics."""


def question(prompt, options, correct, explanations):
    return dict(prompt=prompt, options=dict(zip("ABC", options)), correct=correct,
                explanations=dict(zip("ABC", explanations)))


TEACHING = {
1: dict(
    goal="Explain the difference between a quality, a value of that quality, and an operation on two values.",
    explanation='''Imagine three trays labelled routine, urgent and critical. A request goes in one tray. To ask whether it has higher urgency than another request, we also need to know the order of the trays. The labels alone do not tell a computer that order.

A **dimension** declares one quality along which things can differ. Here that quality is urgency. An **account** declares what its values mean and which operations are legitimate. `ordinal` means ordered labels: we can compare their order, but have not defined numerical distances between them.

Read the following from the inside out:

```racket
(bind request (value urgency urgent))
```

`(value urgency urgent)` constructs one interpreted value: **urgent, according to the urgency account**. `bind` gives that value the name `request` so we can use it later. It does not declare a new dimension. A second binding can hold another value of the same dimension.

Every pair of parentheses groups one form. Its first word says what kind of form it is; the remaining pieces supply its inputs. `urgency` and `request` are identifiers that the model looks up. `"Service urgency"` is explanatory text. The outer `decision-model` groups the whole document; its name labels this example, and `version` selects the grammar. You do not need to understand a separate programming language to read these forms.

The operation `(call compare request baseline)` asks the account carried by `request` to compare it with `baseline`. `(query order ...)` gives the result the display name `order`. That name does not specify the answer. A table could store the same labels, but it would still need an explicit ordering rule to answer this question.''',
    walk='''1. Look up `request`: it is urgent under the urgency account.
2. Look up `baseline`: it is routine under the same account, so comparison is permitted.
3. Consult the declared sequence `routine urgent critical`. Urgent comes later, so the result is `greater`.
4. The query called `missing-name` cannot even find its input. That is an invalid reference. A known input whose value is `?` would instead represent missing information.''',
    checks={
        'prediction': question('For the original model, what should the query `order` return?',
            ['greater', '1', 'urgent'], 'A',
            ['The declared order puts urgent above routine.', 'Ordinal order does not define a numerical gap. Counting positions would add an operation this account has not supplied.', 'Urgent is the input value. Comparison returns a relationship between two inputs.']),
        'diagnosis': question('Which edit repairs the invalid reference while preserving the declared urgency order?',
            ['Rename the query to urgent.', 'Replace misspelled-request with request.', 'Reverse the ordinal labels.'], 'B',
            ['A query name labels an output; it does not bind the missing input.', 'The value is already bound as request. Using that name repairs lookup without changing its meaning.', 'Reversing the labels changes comparison semantics and does not create the missing binding.']),
        'transfer': question('Change only the request binding from urgent to routine. What should `order` become?',
            ['less', 'greater', 'equal'], 'C',
            ['The baseline is also routine, so neither operand is lower.', 'No urgent operand remains after this edit.', 'Both interpreted values are now routine under the same account.'])},
    experiment='''In the representation cell, change only `(bind request (value urgency urgent))` to `(bind request (value urgency routine))`. Leave the ordinal declaration unchanged. Rerun the representation and operations cells. Inspect the row `order`: it should change from `greater` to `equal`. Then restore `urgent`.

To repair the separate failure, replace `misspelled-request` with `request` in the operations cell and rerun that cell. The row should show an urgency value. Renaming the query itself cannot repair an unbound operand.''',
    teachback='''Explain why a request can be renamed without changing the comparison, while reordering the ordinal labels can change it. A sufficient explanation distinguishes the binding's name, its interpreted value, and the account's ordering rule. If you can only repeat “ordinal means ordered,” work through those three parts again.'''),

2: dict(
    goal="Predict why converting a temperature position uses an offset, while converting a temperature change does not.",
    explanation='''A thermometer reading tells you a **position** on a scale. A temperature rise tells you how far you moved along that scale. Both may be written in °C, but they answer different questions. Starting at 10 °C and warming by 10 °C ends at 20 °C; starting at 10 °C and “warming by a reading of 20 °C” has not specified a change.

The account `affine` captures this distinction. Each unit declaration gives a scale and an offset relative to the base unit. Here Celsius is the base, and `(F 5/9 -160/9)` means **C = (5/9) × F − 160/9**. Thus the Fahrenheit zero is in a different place. A difference between readings has no zero-position offset to translate.

```racket
(bind change (call difference warm cold))
(call shift cold change)
```

The first line subtracts two positions and binds a **difference**. The second starts at a position and applies that difference. The result carries its role, so a later operation can check that it received the right kind of value.

Volume uses a `ratio` account: zero volume means absence of volume, and unit changes multiply by a scale without shifting zero. `(L 1000 0)` declares 1000 mL per litre. `(label L)` passes the literal unit name L to conversion; it does not look for a value binding called L. Storing just a number and unit would omit the position/change role that makes these operations safe.''',
    walk='''1. `warm` is 20 °C and `cold` is 10 °C. Their difference is 10 °C, with role `difference`.
2. A position of 20 °C converts to 20 × 9/5 + 32 = 68 °F.
3. A change of 10 °C converts to 10 × 9/5 = 18 °F. Adding 32 here would incorrectly move the zero of a change.
4. `shift` applies the 10 °C change to the 10 °C position and returns the 20 °C position. Its wrong-role counterpart receives two positions, which is why it fails.''',
    checks={
        'prediction': question('The two Celsius positions differ by 10 degrees. What is that change in Fahrenheit?',
            ['50 °F difference', '18 °F difference', '68 °F position'], 'B',
            ['50 applies the position offset to a change. A change uses only the scale factor.', '10 × 9/5 = 18; a difference has no position offset.', '68 °F is the converted warm position, not the gap between the positions.']),
        'diagnosis': question('Why is `(call shift cold warm)` invalid?',
            ['Celsius is not declared.', 'The value 20 is too large.', 'The second operand is a position, but shift requires a change.'], 'C',
            ['Celsius is the declared base unit of temperature.', 'There is no such upper bound in this account; the failure is about role.', 'Replace warm with change. Its difference role is exactly what shift consumes.']),
        'transfer': question('Replace warm with `(value temperature 68 F)`. Does the physical gap from cold change?',
            ['No; it is the same gap, now returned in F by difference.', 'Yes; the gap is now 58 °C.', 'Yes; all Fahrenheit values are greater.'], 'A',
            ['68 °F and 20 °C are equivalent positions. The returned difference is 18 °F.', 'Subtracting the written numerals ignores their units.', 'A change of representation does not make the represented temperature greater.'])},
    experiment='''Replace `(value temperature 20 C)` with `(value temperature 68 F)` in the representation. Rerun that cell and the operations. The query name `change-C` stays the same, but its returned unit is now F and its magnitude is 18: names do not control result units. `reconstructed` should still represent 20 °C. Repair `wrong-role` by changing its second operand from `warm` to `change`.''',
    teachback='''Using a ruler as an analogy, explain the difference between a marked position and a distance between two marks. Your explanation should account for why changing the ruler's zero moves positions but leaves distances unchanged, and why the DSL needs a role as well as a unit.'''),

3: dict(
    goal="Distinguish an unknown coordinate from an inapplicable one, and explain the domain rule that enforces the difference.",
    explanation='''Suppose one surface is gray and another is colored but has not been measured. Asking for the colored surface's hue could be answered by a measurement. In this model, asking for the gray surface's hue cannot: hue is declared to apply only to chromatic surfaces. These are two different reasons for having no number.

A **domain** groups qualities whose values must be interpreted together. Its job here is more than collecting fields: it checks a joint condition.

```racket
(requires hue (chroma chromatic))
```

Within this domain, hue applies exactly when chroma is chromatic. Therefore a gray state must use `na` for hue; a chromatic state can contain a hue or `?` if it is unknown. `state` supplies all the domain's coordinates together, and `source` records where that state came from.

The hue dimension is `angular 360 degree`. A complete turn returns to the same position. This account licenses a circular gap, so distance across the 0°/360° seam differs from ordinary subtraction. `view` selects one coordinate from a valid joint state while retaining the coordinate's meaning and recording that other context has been left out. Merely accessing a raw dictionary field would not perform these checks.''',
    walk='''1. The gray state says `chroma achromatic`. The domain rule therefore requires `hue na`; the state passes joint validation.
2. Viewing gray's hue returns `inapplicable`. Measuring more accurately would not fix that under this model.
3. The unknown colored state says `chroma chromatic` and `hue ?`. Hue applies, but its value is missing, so a gap cannot yet be computed.
4. The measured hue is 359°. To reach 1° across the seam takes 1° to 360° and 1° more: the circular gap is 2°.''',
    checks={
        'prediction': question('What gap should the angular account return between 359° and 1°?',
            ['358°', 'unknown', '2°'], 'C',
            ['358 is the ordinary absolute difference; the circular account uses the shorter path around the seam.', 'Both hues are known; the periodic account can compute their gap.', 'The shorter circular path crosses 360°/0° and has length 2°.']),
        'diagnosis': question('How should an achromatic state encode its hue under this rule?',
            ['na', '?', '0'], 'A',
            ['na states that the coordinate does not apply.', '? says hue applies but its value is missing; that contradicts this achromatic state.', '0 is a specific hue, not an absence of hue.']),
        'transfer': question('Replace the unknown chromatic hue with 1°. What happens to its gap from 1°?',
            ['It becomes inapplicable.', 'It becomes zero.', 'It stays unknown.'], 'B',
            ['Chroma is still chromatic, so hue still applies.', 'Both applicable, known hues are now 1°.', 'The edit supplies precisely the missing coordinate.'])},
    experiment='''Change `(hue ?)` to `(hue 1)` in `unknown-color`, rerun representation and operations, and inspect `missing-hue-gap`. Then repair the operations cell's contradictory state by changing `(hue 90)` to `(hue na)`. Try `?` in that same spot: it should still be invalid, since applicability and missingness are separate questions.''',
    teachback='''Describe one observation that would resolve unknown hue, and explain why the same observation does not repair inapplicability. Include which declaration would have to change if you wanted gray to have a numerical hue in a different model.'''),

4: dict(
    goal="Use possible values to distinguish included, excluded, unresolved and inconsistent assessments.",
    explanation='''The item has not been measured as exactly 6. It is known only to be somewhere from 5 through 7. That distinction matters because the property sweet begins at 6. Choosing the midpoint would quietly replace partial information with a more precise claim.

A **property** declares which values count as satisfying it. A **description** declares which values are still possible for a particular item at a particular time. Assessment compares these two sets. It returns included if all possibilities satisfy the property, excluded if none do, and unresolved if some do and some do not.

```racket
(box (sweetness (interval 6 10)))
(values (sweetness (interval 5 7)))
```

The first line supplies the property's boundary; the second supplies the item's information. `box` is a combination of coordinate constraints, here only one interval. `space` names the shared collection of domains within which these regions can be compared. `claims` would hold attributed category memberships; it is empty here because this example supplies measurements only.

`refine` intersects the current possibilities with new accepted evidence. It creates a new description without overwriting the old one. If the intersection is empty, the evidence is inconsistent. Treating a conflicting report as an ordinary replacement would erase the disagreement.''',
    walk='''1. Start with possible sweetness values [5,7]. The sweet region is [6,10].
2. Value 5 is a witness outside sweet; value 6 is a witness inside. Both remain possible, so assessment is unresolved.
3. Accept a new measurement of 7. Intersect [5,7] with {7} to obtain {7}. Every remaining value is sweet, so the refined description is included.
4. Instead accept a measurement of 4 at the same item and time. [5,7] and {4} have no overlap. The result is inconsistent evidence, not an ordinary excluded item.''',
    checks={
        'prediction': question('Is the original item, known only within [5,7], included in sweet [6,10]?',
            ['Yes, because the midpoint is 6.', 'Unresolved, because both inside and outside values remain possible.', 'Excluded, because 5 is outside.'], 'B',
            ['The midpoint was not observed. Membership must account for all remaining possibilities.', 'There are possible witnesses on both sides of the boundary.', 'One outside possibility prevents inclusion but does not establish that every possibility is outside.']),
        'diagnosis': question('What does refining [5,7] with an accepted measurement of 4 produce?',
            ['An inconsistent description with no remaining possibilities.', 'An ordinary excluded description at 4.', 'A physical change from 6 to 4.'], 'A',
            ['Intersection is empty. The two reports cannot both describe this item at this time.', 'Replacement would discard the initial evidence; refine preserves both constraints.', 'Refinement changes an information state, not the physical item.']),
        'transfer': question('If the initial interval becomes [6,7], what is its assessment before refinement?',
            ['Unknown', 'Excluded', 'Included'], 'C',
            ['An exact point is unnecessary: every remaining possibility can already be checked.', 'Both interval endpoints and all values between them satisfy sweet.', 'All of [6,7] lies within the property [6,10].'])},
    experiment='''Change the initial `(interval 5 7)` to `(interval 6 7)` and rerun representation and operations. Inspect `initial`; no additional measurement is now needed for inclusion. Next try `(interval 2 4)`: `initial` should be excluded, while refinement to 7 becomes inconsistent. Compare those two statuses rather than treating both as “not sweet.”''',
    teachback='''Explain why unresolved and inconsistent are different. Use the actual sets of possible values: unresolved retains values on both sides; inconsistent retains none. Also explain why refinement leaves the original description available.'''),

5: dict(
    goal="Predict how intersection, union and projection change a boundary without changing an observed object.",
    explanation='''Picture a grid: color along one axis, size along the other. The red property selects every red point, whatever its size. Small selects every point with size from 0 to 3, whatever its color. Their boundaries constrain different domains in the same space.

Intersection means **both constraints must hold**. Union means **at least one must hold**. Projection deliberately forgets a domain's constraint. These operations construct regions; they do not repaint or resize an object.

```racket
(bind red-small (call intersect red small))
(bind size-only (call project red-small (labels extent)))
```

The first region requires red and small. The second keeps only the `extent` domain's restriction, so color becomes unrestricted. `labels` supplies a list of literal domain names. Projection keeps the surrounding space, allowing comparison with the same descriptions afterward.

The name `blue-small` refers to a description whose actual coordinates are blue and 2. The words in its identifier do no checking. Assessing this point against several regions lets us see what each operation changed. A single broad bounding box would generally add points to a union that satisfies neither original constraint; exact union retains the actual alternatives.''',
    walk='''1. Test the blue, size-2 point against red-small. It satisfies small but fails red, so the intersection excludes it.
2. Test the same point against red-or-small. Satisfying small is enough for the union, so it is included.
3. Project red-small onto extent. The result still requires size ≤ 3 but no longer requires red, so the same point is included.
4. Every red-small point is red, proving subset in that direction. A blue size-0 point witnesses why size-only is not a subset of red-small.''',
    checks={
        'prediction': question('Which regions include a blue object of size 2?',
            ['Only red-small.', 'All three regions.', 'Red-or-small and size-only.'], 'C',
            ['The intersection still requires red, which this object fails.', 'Red-small excludes a blue object even when it is small.', 'The union accepts the small branch, and projection has forgotten color.']),
        'diagnosis': question('Why does projection admit blue objects?',
            ['It changes their observed color.', 'It removes the color constraint from the region.', 'It defines blue as a subtype of red.'], 'B',
            ['Descriptions remain unchanged; this operation changes a region.', 'Forgetting the appearance domain leaves only the extent constraint.', 'No category hierarchy is involved.']),
        'transfer': question('Change the blue object from size 2 to size 8. Which of these regions now includes it?',
            ['None of the three.', 'Red-or-small.', 'Size-only.'], 'A',
            ['It is neither red nor small; all three regions exclude this point.', 'A union needs at least one satisfied branch; neither is satisfied now.', 'Projection forgot color, but retained the small-size restriction.'])},
    experiment='''Change `(size (one 2))` to `(size (one 8))` in the description and rerun representation and operations. Inspect the first three assessments. Restore size 2, then change projection from `(labels extent)` to `(labels appearance)`. It now retains red and forgets size, so the blue point is excluded by the projected region.''',
    teachback='''Name a point in red-or-small but not red-small, and explain which branch admits it. Then explain why projecting onto extent is an abstraction of the boundary rather than an observation about the object.'''),

6: dict(
    goal="Separate attributed category membership, measured property membership and a defeasible expectation.",
    explanation='''“This animal is a bird” and “birds typically fly” have different jobs. The first attributes membership in a category. The second supports a prediction when better information is absent. If the animal cannot fly, the prediction may fail without the animal ceasing to be a bird.

Here `property flying` is a precise boundary on a yes/no capability coordinate. The `concept bird` is an attributed category with no supplied geometric boundary. `(boundary ?)` says that boundary is unavailable; it does not say no birds exist.

```racket
(concept penguin ... (parents bird) (typical (flying no)) ...)
```

This excerpt means: a penguin counts as a bird, and its more specific default expectation is that the flying property does not hold. The `...` above marks omitted clauses for explanation; the executable cell below contains the complete form. The `typical` entry is not a necessary membership rule.

`claims bird` records an attributed category. `identify` adds a category identification; `is-a` follows attributed inclusion paths. `expect` combines defaults with observations, while `assess` needs an actual boundary. Keeping these operations separate prevents a failed expectation from deleting membership.''',
    walk='''1. The initial animal has a bird claim and unknown flight capability. With no contrary observation, the bird default expects flight.
2. Adding a penguin identification makes the more specific default applicable. It expects no flight, while parent inclusion still supports bird membership.
3. Geometric assessment cannot decide membership because the bird boundary is unavailable. That does not undo the attributed claim.
4. An observation of flightlessness defeats the initial bird expectation. It refines capability evidence, leaving the category claim in place.''',
    checks={
        'prediction': question('After identifying the animal as a penguin, what should happen?',
            ['Expect no flight, while retaining bird membership.', 'Delete bird membership.', 'Assert a measured probability of zero flight.'], 'A',
            ['The subtype supplies a more specific default and inherits the parent category.', 'A contrary default is not a negation of the parent category.', 'The declared expectations are qualitative; no probability was supplied.']),
        'diagnosis': question('Why does geometric assessment return boundary-unavailable?',
            ['The animal has no category claims.', 'Flight was observed as false.', 'No geometric bird boundary was declared.'], 'C',
            ['The description explicitly carries a bird claim; claims and boundaries are different inputs.', 'Unknown boundary remains a problem regardless of whether flight is observed.', 'An attributed inclusion path does not supply a region for geometric assessment.']),
        'transfer': question('Start with `(flight (one no))` instead of unknown flight. What happens to the bird default?',
            ['It overrides the observation.', 'It is defeated; bird membership remains.', 'It removes the animal from the model.'], 'B',
            ['A default cannot erase contrary accepted observations.', 'Observation defeats this expectation without deleting category claims.', 'The description remains meaningful and retains its evidence.'])},
    experiment='''Replace `(flight ?)` with `(flight (one no))` in the initial description. Rerun representation and operations. Compare `bird-default` with `observation-keeps-category`: the first should be defeated and the second included. Restore unknown flight, then replace `penguin` with `bird` in the identify operation to see the less specific default again.''',
    teachback='''Explain why “bird,” “has flying capability,” and “is expected to fly” require different queries in this model. Include what evidence each query consumes and why one failed expectation cannot answer all three questions.'''),

7: dict(
    goal="Calculate a distance from its declared weights and explain why similarity alone does not establish membership or preference.",
    explanation='''Similarity needs a question: similar in which respects, and with how much importance given to each? Two items can match an apple prototype differently. A matches its sweetness but differs in roundness; B matches its roundness but differs in sweetness. The observations alone cannot say which mismatch matters more.

A **prototype** is a stipulated representative point. A **geometry** supplies the rules for measuring differences from it. Here each domain has one dimension, both normalization scales are 1, and both dimension weights are 1. Within-domain Euclidean distance therefore reduces to the ordinary absolute gap in that coordinate. Across domains, `additive` means add the weighted domain distances.

```racket
(domain-weights (taste 3) (shape 1))
(dimension-weights (sweetness 1 1) (roundness 1 1))
```

The first line says to count a taste mismatch three times as much as a shape mismatch. In each entry of the second line, the numbers are normalization scale and dimension weight. A scale converts a coordinate gap to the comparison scale; a weight expresses its importance. They are declared modeling choices, not measurements inferred from the items.

The alternative balanced geometry uses equal domain weights. Both geometries examine the same prototype and observations. Neither declares a boundary for apple membership or a rule for choosing which fruit to buy.''',
    walk='''1. The prototype is sweetness 8, roundness 9. A is (8,1), giving gaps (0,8). B is (3,9), giving gaps (5,0).
2. Balanced distance for A is 1 × 0 + 1 × 8 = 8. For B it is 1 × 5 + 1 × 0 = 5, so B is nearer.
3. Taste-focused distance for A is 3 × 0 + 1 × 8 = 8. For B it is 3 × 5 + 1 × 0 = 15, so A is nearer.
4. Nothing about either item changed. The comparison context changed. There is still no category boundary to assess.''',
    checks={
        'prediction': question('Under the taste-focused geometry, which item is nearer?',
            ['B, because its balanced distance is smaller.', 'A, because its distances are 8 versus B’s 15.', 'Both are necessarily apples.'], 'B',
            ['The new geometry reweights the gaps; balanced results do not transfer unchanged.', 'A has no taste mismatch, while B’s gap of 5 receives weight 3.', 'Distance does not supply a category boundary.']),
        'diagnosis': question('Does the smaller distance prove that the person prefers A?',
            ['Yes, distance is always utility.', 'Yes, A matches one coordinate exactly.', 'No, no preference or choice policy was supplied.'], 'C',
            ['Similarity and preference are separate meanings; this geometry supplies only the former.', 'An exact match on one coordinate does not create a preference relation.', 'A distance query cannot invent the missing preference or policy.']),
        'transfer': question('Change the taste-focused domain weight from 3 to 8/5. What happens?',
            ['A and B tie at distance 8.', 'A moves to distance 5.', 'B moves to distance 3.'], 'A',
            ['A remains 8; B becomes (8/5) × 5 = 8.', 'A’s taste gap is zero, so reweighting taste leaves its shape contribution of 8 unchanged.', 'Multiply B’s gap of 5 by 8/5; do not subtract the weight.'])},
    experiment='''In the taste-focused geometry only, change `(taste 3)` to `(taste 8/5)`. Rerun representation and operations. Compare the two taste-focused distances: both should be 8. Then try `(taste 1)` and compare them with the balanced results. Observe that both geometries continue to use the unchanged A and B descriptions.''',
    teachback='''Reproduce the four original distances using the coordinate gaps and domain weights. Then explain which additional object would be needed to turn a distance into a membership judgment, and why a choice would need more than that.'''),

8: dict(
    goal="Distinguish changing an adequacy standard from refining evidence about the measured quantity.",
    explanation='''A reserve covers three to five months of spending. Whether that is enough depends on how long the interruption lasts. Reserve coverage and interruption duration have different meanings even when both are expressed in months. Matching unit names does not state which comparison is relevant.

The relation explicitly connects those qualities: a reserve covers an interruption when its duration is at least the interruption duration. Its `warrant` records the assumption that both base units use the same month convention. Without that alignment, identical unit spellings would be insufficient.

```racket
(bind adequate (call specialize covers reference))
```

To **specialize** a relation is to fix one participant. Fixing the interruption at four months turns the two-part relation into a property of reserve coverage: reserve ≥ 4. The new property can assess a reserve value without being given the reference again.

Changing the reference creates a different criterion, while the observed [3,5] remains unchanged. Refinement asks a different question: if we accept new evidence that the existing criterion holds, which observed possibilities remain? That narrows knowledge about the reserve. It does not alter the reference or deposit money.''',
    walk='''1. Specialize `covers` with the four-month reference. The resulting threshold is reserve ≥ 4.
2. Compare [3,5] with that threshold: 3 fails and 5 satisfies it, so assessment is unresolved.
3. Specialize a second property at six months. Every value in [3,5] fails that stricter threshold, so assessment is excluded.
4. Accept evidence that the four-month property holds. Intersect [3,5] with [4,∞) to retain [4,5]. This is a new information state; the original stays available.''',
    checks={
        'prediction': question('Against the four-month reference, how should [3,5] be assessed?',
            ['Included because 5 exceeds 4.', 'Excluded because 3 is below 4.', 'Unresolved because both outcomes remain possible.'], 'C',
            ['One sufficient possibility does not prove every possibility is sufficient.', 'One insufficient possibility does not prove all possibilities fail.', 'The interval straddles the specialized threshold.']),
        'diagnosis': question('Why is direct compare across reserve and interruption invalid even with month units?',
            ['The qualities have distinct identities; the warranted relation supplies their connection.', 'All interval comparisons are forbidden.', 'Month is not a numerical unit.'], 'A',
            ['Same units alone do not authorize a cross-quality comparison.', 'This query uses known scalar values; the relevant failure is quality identity.', 'Both accounts explicitly declare month units.']),
        'transfer': question('Change the initial reference to 2 months. What does refining [3,5] by that property retain?',
            ['[2,5]', '[3,5]', '[4,5]'], 'B',
            ['Refinement removes possibilities; it cannot add 2 to the original interval.', 'Every original possibility already covers two months, so none is removed.', '[4,5] was tied to the old four-month criterion.'])},
    experiment='''Change `(value interruption 4 month)` to `(value interruption 2 month)` in the reference binding, then rerun representation and operations. Inspect `current-assessment`, `observation-retained`, and `evidence-refines`. The assessment becomes included, and refinement now retains [3,5]. The separately constructed six-month property is unchanged.''',
    teachback='''Explain the difference between “we now require six months” and “we learned the reserves cover at least four months.” Identify which object changes in each sentence and why neither sentence by itself reports a world event.'''),

9: dict(
    goal="Trace a conditional process prediction and distinguish its result from a new measurement or reported event.",
    explanation='''Knowing the starting volume does not by itself establish the final volume. If liquid spills, the final amount changes. A conservation model needs both the quantity and evidence that its assumptions hold.

The `process` declaration says which interpreted quantity is conserved and names its required conditions. The `conditions` value supplies yes, no or unknown for each condition. These are explicit inputs to prediction, not facts the runtime discovers by running the model.

```racket
(call predict pour before checked)
```

This asks: under the checked conditions, what does this process model predict from the starting quantity? Its result is a record containing the before/after quantities, assumptions and status. It is deliberately not just another volume value. That structure lets later operations distinguish a model claim from a measurement.

The height operation is declared `unimplemented`: its meaning and missing geometry requirements are recorded, but no computation is provided. This differs from `unsupported`, where an account does not license an operation at all. It also differs from `unknown`, where missing input evidence prevents an otherwise available computation.''',
    walk='''1. `before` is an interpreted quantity of 250 mL.
2. `checked` supplies yes for no loss, no addition and unchanged material conditions. The conservation model can therefore predict 250 mL afterward.
3. The result records a conditional prediction and does not assert that pouring occurred. An unknown no-loss condition prevents that prediction from becoming definite.
4. Converting the whole prediction record to litres is unsupported. Conversion needs a volume quantity; the record is a different kind of object.''',
    checks={
        'prediction': question('What does the all-yes result establish?',
            ['The model predicts 250 mL afterward under its stated conditions.', 'A real pour occurred.', 'The final volume was measured as 250 mL.'], 'A',
            ['It is a conditional model result with the premises retained.', 'Prediction does not assert a world event.', 'No new observation was supplied; a predicted amount is not a measured one.']),
        'diagnosis': question('What is the minimum repair for a query intended to convert the known starting amount to litres?',
            ['Delete the process assumptions.', 'Change convert prediction to convert before.', 'Mark occurred as true.'], 'B',
            ['Removing assumptions would weaken the prediction, not make its record a quantity.', 'before is already the interpreted 250 mL quantity that conversion consumes.', 'Inventing occurrence would neither supply a measurement nor repair the operand type.']),
        'transfer': question('Set no-loss to no in checked. What should predict return?',
            ['A prediction of zero volume.', 'A prediction of 249 mL.', 'Inapplicable.'], 'C',
            ['Failure of conservation does not specify how much was lost.', 'No loss amount was supplied.', 'A required premise is false; this conservation model does not apply.'])},
    experiment='''Change `(no-loss yes)` to `(no-loss no)` in `checked` and rerun representation and operations. `predicted-volume` should become inapplicable; using that failed binding in conversion should become blocked. Then change `(call convert prediction (label L))` to `(call convert before (label L))`: the starting quantity still converts to 0.25 L.''',
    teachback='''Explain the different missing pieces behind unknown evidence, an unimplemented height operation, and an unsupported conversion of a prediction record. State what new observation would be needed before claiming that a real transfer had the predicted outcome.'''),

10: dict(
    goal="Tell a source category code from a measured quantity and preserve the meaning of missing source data.",
    explanation='''The source stores several numbers, but they do not all mean the same kind of thing. Income code 20 identifies the bracket $60,000–$74,999. It does not mean twenty dollars. The working-hours entry 40 is explicitly decoded as a measured quantity of 40 hours. Adult count is unavailable, not zero.

A **codebook** attaches meanings to source codes. For income, `coded ordinal` lists categories in increasing order, licensing comparison but not arithmetic on the code numerals. For hours, the entry includes an explicit `(value 40 hour)` mapping into a ratio account, which licenses unit conversion.

```racket
(recorded 20 "$60,000 to $74,999")
(missing "y" "not available in this year")
```

The first form preserves both source code and label; the runtime checks that they match the codebook. The second preserves why a source value is absent. `observation` also records a source pointer. `category income 23` constructs a comparison value, but does not report that P0001 had that income.

`record` collects heterogeneous fields. Unlike the color domain, it supplies no joint applicability constraint between income, hours and household size. A field `view` returns its interpreted value and carries along the original coding and attribution.''',
    walk='''1. View income in the profile. The result retains code 20, its bracket label and its source, interpreted under the income account.
2. Compare it with category 23. The codebook lists the first bracket below the second, so the result is less. Dividing 20 by 23 would be arithmetic on identifiers, not an income ratio.
3. Decode 40 working hours, then convert units: 40 × 60 = 2400 minutes. Source coding remains in the provenance.
4. View adults. The result is an unknown quantity with missing tag y; no count is invented.''',
    checks={
        'prediction': question('Which operation is licensed by the supplied interpretations?',
            ['Compute an income ratio as 20/23.', 'Convert the recorded 40 hours to 2400 minutes.', 'Treat missing adults as zero people.'], 'B',
            ['Income codes identify ordered brackets; their arithmetic ratio has no declared meaning.', 'The codebook explicitly maps the hours observation to a ratio quantity.', 'Missingness preserves absent information rather than an observed zero.']),
        'diagnosis': question('Why is income code 20 paired with the $110,000–$129,999 label invalid?',
            ['The dollar sign cannot appear in text.', 'Income must be an exact salary.', 'Code and label disagree with the declared codebook.'], 'C',
            ['Quoted labels may contain dollar signs.', 'The income account intentionally represents brackets.', 'The higher bracket is assigned code 23, so this pair contradicts the codebook.']),
        'transfer': question('Compare the observed income with `(category income 20)` instead. What is the result?',
            ['equal', '20 dollars', 'unknown'], 'A',
            ['Both inputs identify the same declared bracket.', 'A code remains a category identifier.', 'The source category and its matching codebook entry are known.'])},
    experiment='''In the operations cell, change only the comparison query's `(category income 23)` to `(category income 20)` and rerun it. The ordering should become equal. Repair the last query by pairing the higher bracket label with code 23. These are teaching edits; keep the original recorded P0001 values in the representation.''',
    teachback='''Explain why hours can be converted but income codes cannot be divided, even though both source codes are numbers. Identify the declaration that licenses each operation, and distinguish constructing a category from attributing an observation to a respondent.'''),

11: dict(
    goal="Explain why meaningful options and a true comparison still do not supply a choice rule.",
    explanation='''A household has reserves covering five months. A comparison can tell us that five is at least four. That mathematical truth does not say whether the respondent uses four months as their criterion, which answer they choose, or whether they answered at all.

A `decision` describes one choice, including its subject, participants, available information and alternatives. Here the alternatives are closed: these two offered answers exhaust the modeled options. Each `answer` contains an interpreted adequacy value. Renaming the option identifier `yes` would not change that meaning.

There are two naming scopes. `ref household` refers to an entity local to this decision. `datum observed` reaches the outer value binding; `quality reserve` reaches the outer dimension. Explicit crossings keep a local content name from being confused with a measured value or its interpretation.

```racket
(define enough (>= (datum observed) (value reserve 4 month)))
```

This defines a piece of content called enough. It does not assert that anyone believes it or uses it. A `context` records an outer source-described claim such as the measurement. Finally, `policy unknown` records the absence of a supplied resolution procedure. A useful representation can retain this absence without guessing a plausible rule.''',
    walk='''1. The information clause attaches the observed five-month quantity to the household.
2. Evaluating `enough` delegates comparison to the reserve account. The quantities have the same quality and unit, and 5 ≥ 4 is true.
3. The alternatives query shows the meaning of each offered answer: adequate or inadequate. It does not select one.
4. Resolve looks for the policy, finds it explicitly unknown, and returns unresolved. It cannot promote the definition enough into an unstated choice rule.''',
    checks={
        'prediction': question('With observed reserves of five months, which pair of results is correct?',
            ['Comparison true; choice resolved to yes.', 'Comparison unknown; choice resolved to no.', 'Comparison true; choice unresolved.'], 'C',
            ['A true condition does not select an option without a policy connecting them.', 'Both quantities are known, while no resolver is supplied.', 'The mathematical comparison is available; the choice procedure is absent.']),
        'diagnosis': question('Which declaration says that the household actually chose an option?',
            ['None of the displayed declarations.', 'The option identifier yes.', 'The definition enough.'], 'A',
            ['Options and content are present, but no adoption report is supplied.', 'An option name identifies an alternative rather than an adoption event.', 'A named comparison is neither a policy nor a reported choice.']),
        'transfer': question('Change observed reserves to two months. What should change?',
            ['The choice must become no.', 'The comparison becomes false; choice remains unresolved.', 'The measurement must be deleted.'], 'B',
            ['Selecting no would still require a supplied rule or adoption report.', '2 ≥ 4 is false, but the missing policy remains missing.', 'The edited measurement remains representable; a failed threshold does not invalidate it.'])},
    experiment='''Change `(value reserve 5 month)` to `(value reserve 2 month)` in the outer binding, then rerun representation and operations. Compare the `comparison` and `unresolved-choice` rows. Next rename option IDs `yes` and `no` to `a` and `b`: the alternatives query should retain the same adequacy values.''',
    teachback='''Explain what is known in this model and what additional evidence would be needed to represent a person's choice rule or reported choice. Your answer should distinguish a quantity, a comparison, an alternative's meaning, a policy and adoption.'''),

12: dict(
    goal="Keep an event inside a belief separate from an outer occurrence report, an adopted choice and a prescribed response.",
    explanation='''The host requests a visit. The visitor chooses the visit and believes it occurred. This account still does not directly report that the visit occurred. People can believe an event happened without the account independently asserting that event.

`visit` is a relation with roles: visitor, host, place. The local name `trip` abbreviates that full activity. `requests` adds who asks whom to perform it; `permission` records who permits whom to do what. These relations preserve role differences that a bag of words would lose.

```racket
(context (believes (ref visitor) accepts
  (occurs (ref trip) (ref now) occurred)))
```

Read the nesting outward: first describe the visit's occurrence, then place that proposition inside the visitor's belief, then attribute that belief as a context. Only the belief is the outer claim. Extracting its nested occurrence as an independent event would change the account.

`support` records a supporting reason without making it sufficient for selection. `selected` explicitly reports adoption of an option. `implementation` supplies a cue-response commitment; querying `response` with a true cue returns a prescription, not an executed action. The unknown policy preserves our inability to reconstruct how the reported choice was reached.''',
    walk='''1. The requests query retrieves the outer request with host, visitor and the complete visit activity.
2. The believes query retrieves a belief whose content includes an occurrence. The occurs query finds no outer occurrence claim, so it returns an empty list.
3. The selected query retrieves the separately reported adoption. This remains available even though resolve cannot recover the missing procedure.
4. A supplied true cue activates the commitment's prescribed visit. This query does not add an occurrence to the account.''',
    checks={
        'prediction': question('What should the outer occurs query return for the original account?',
            ['An empty list.', 'The nested believed visit as a verified event.', 'The selected option as an occurrence.'], 'A',
            ['The account has an occurrence inside a belief, but no outer occurrence context.', 'Flattening the belief would remove its attribution and change the meaning.', 'Adoption and activity occurrence are distinct relations.']),
        'diagnosis': question('Does an unresolved resolver contradict the reported selected option?',
            ['Yes; a choice report is illegal without a policy.', 'Yes; the selected report must be deleted.', 'No; adoption may be reported even when its procedure is unknown.'], 'C',
            ['Representing a reported outcome does not require reconstructing its reasoning.', 'Deleting it would lose supplied content merely because a different kind of evidence is absent.', 'Choice status and recoverable reasoning are separate information.']),
        'transfer': question('Change only the external response cue from true to false. What follows?',
            ['The historical choice disappears.', 'The commitment response is inactive; the reported choice remains.', 'The visit is reported not to have occurred.'], 'B',
            ['A hypothetical query input does not rewrite the source-described adoption.', 'The query changes which prescription is active, not the stored account.', 'An inactive prescription is not a report about an event.'])},
    experiment='''Change `(truth #t)` to `(truth #f)` in the response query and rerun the operations. Compare `prescribed-response` with `adopted-option`: only the former changes. To explore role distinctions, change the representation's `requests` to `commands`; the old request query should become empty until its `(label requests)` is changed to `(label commands)`.''',
    teachback='''In your own words, distinguish “believes the visit occurred,” “selected the visit,” and “is prescribed to visit.” Explain which of those claims is present, which query retrieves it, and why none alone establishes an outer occurrence report.'''),

13: dict(
    goal="Separate a set of possible states from a probability distribution and from a valuation weight.",
    explanation='''Suppose reserves could cover four or six months. Listing those possibilities does not say whether they are equally likely. A separate declaration assigns probabilities of one quarter and three quarters. Those numbers add information beyond the support itself.

The **support** names which states a distribution ranges over. Here `(possibilities closed ...)` lists two exact interpreted states, whereas `range` describes all values between inclusive base-unit bounds. A value can lie inside the range without belonging to the two-state list.

```racket
(mass (value reserve 6 month) 3/4)
```

This assigns probability 3/4 to the six-month state. The distribution must supply each state once, use nonnegative exact masses and sum to one. The probability query identifies states by their interpreted meaning, so half a year can match six months. It does not match merely by written numeral.

`uncertain` attributes a possibility account to a holder. A separate `weight` assigns a valuation parameter to a consideration in a model; 0.9 there is not a 90% probability. Using the same numeric storage type does not make two quantities interchangeable.''',
    walk='''1. The closed support contains exactly four months and six months. The separate range contains five months too; it is a different object.
2. Normalize the query state: 1/2 year × 12 months per year = 6 months.
3. Locate that state in the declared distribution and return its mass 3/4, displayed as 0.75.
4. A query about five months returns not-in-support. A query against the support or valuation weight fails because neither object supplies a distribution of masses.''',
    checks={
        'prediction': question('What probability does the declared distribution give half a year?',
            ['0.5 because the query contains 1/2.', '0.75 because half a year identifies the six-month state.', '0.9 because that is the valuation weight.'], 'B',
            ['1/2 is a quantity in years, not a probability mass.', 'Unit conversion identifies the state; its separately declared mass is 3/4.', 'A valuation parameter is not part of this distribution.']),
        'diagnosis': question('What is missing when someone infers a 50/50 distribution merely from two possibilities?',
            ['An explicit basis for assigning those probability masses.', 'A third possible state.', 'A valuation weight greater than one.'], 'A',
            ['Listing states does not license equal probabilities; their masses need to be supplied.', 'Two states are enough for a distribution when their masses are known.', 'Valuation weights do not fill in probability masses.']),
        'transfer': question('Change only the first mass from 1/4 to 1/2, leaving the second at 3/4. What happens?',
            ['The model silently normalizes them.', 'The six-month probability becomes 0.5.', 'The representation is rejected because masses sum to 5/4.'], 'C',
            ['This grammar requires a valid declared distribution; it does not silently rewrite masses.', 'The second mass was not edited, and the combined declaration is now invalid.', 'The total exceeds one. Set both masses to 1/2 to create the proposed equal distribution.'])},
    experiment='''Change both masses to `1/2` in the representation and rerun representation and operations. `six-month-chance` should become 0.5. Then, as a deliberate failure, leave the second mass at 3/4 while the first is 1/2. Run the representation cell: it should reject the invalid total. Restore valid masses and rerun representation before operations.''',
    teachback='''Explain the meanings of the numbers 6, 3/4 and 0.9 in this model, including their units or roles. Then explain why five months belongs to the range but is absent from the finite distribution's support.'''),

14: dict(
    goal="Trace an ordered policy through known false, matching and unknown guards without inferring adoption or execution.",
    explanation='''The earlier decision lesson left its choice rule unknown. Here we deliberately supply a hypothetical policy: critical requests receive emergency handling, urgent requests priority handling, and the rest normal handling. This makes a computed answer possible, while keeping its hypothetical basis visible.

Each rule asks an interpreted operation for a judgment and checks that judgment against an expected one.

```racket
(test (call compare request (value urgency critical)) equal)
```

There are two steps here. The comparison returns less, equal or greater. The test then asks whether that returned judgment is equal. “Less” does not satisfy a test expecting equal, but it is a known mismatch, so the next rule can be visited.

Rules are ordered: the first matching rule chooses its explicit alternative. `otherwise` is allowed only after every earlier test is known not to match. An unknown result is not false. If the first guard is unknown, a later choice might be wrong if that first guard would actually match, so resolution stops.

`resolve` returns the chosen option, its interpreted meaning and the visited checks. It does not assert that a person adopted the option or carried out an activity. Those claims would require separate content.''',
    walk='''1. The request is urgent. Comparing urgent with critical returns less. The first rule expects equal, so it does not match.
2. Compare urgent with urgent: the result is equal. This matches the second rule and selects sooner, whose answer meaning is priority handling.
3. Stop at that first match; otherwise is not used. The trace contains the two visited checks.
4. No adoption or event context was supplied. The two corresponding queries therefore remain empty even though computation resolved an option.''',
    checks={
        'prediction': question('For the original urgent request, which option is resolved?',
            ['immediate, because the first rule always wins.', 'standard, because urgent is less than critical.', 'sooner, after the second rule matches.'], 'C',
            ['The first rule wins only if its test matches; less does not match equal.', 'A known false first guard permits the next rule, not an immediate jump to otherwise.', 'The critical equality test fails and the urgent equality test succeeds.']),
        'diagnosis': question('Why cannot an unknown first guard simply be skipped?',
            ['It might match if known, changing which first rule should win.', 'Unknown always means critical.', 'Otherwise is never executable.'], 'A',
            ['Skipping it would pretend missing evidence was a known false result.', 'Unknown retains multiple possibilities rather than selecting a particular urgency.', 'Otherwise is executable when all preceding guards are known false.']),
        'transfer': question('Change request to routine. What is the computed result and trace length?',
            ['immediate; one visited rule.', 'standard; two visited rules.', 'unresolved; zero visited rules.'], 'B',
            ['Routine does not equal critical, so the first rule does not select immediate.', 'Both equality tests are known false, so otherwise selects standard after two checks.', 'Routine is a known ordinal value; both comparisons can be evaluated.'])},
    experiment='''Edit only the request binding. Try `critical`: `result` should be immediate with one visited check. Try `routine`: it should be standard with two checks. Try `?`: it should be unresolved with an unknown first check and no option. Rerun representation, operations and the trace cell after each edit. The reported-adoption and reported-events rows remain empty.''',
    teachback='''Walk through all three edits without looking at the output. Explain the difference between a comparison judgment and a rule match, why an unknown guard stops the sequence, and what a computed result still does not tell us about the world.'''),
}

# Worked short answers for the free-response exercise, not automatic prose grades.
EXPLANATION_ANSWERS = {
    1: "The name request only lets us find a value. That value is urgent under the urgency account, whose declaration puts routine below urgent. Renaming the binding consistently leaves those inputs and that rule unchanged. Reordering the account's labels changes the rule, so it can change the comparison. Neither change gives us a numerical distance between the labels.",
    2: "A temperature reading is like a mark on a ruler, while a temperature change is like the distance between two marks. Moving the ruler's zero changes the number at a mark but not the distance between marks. Celsius-to-Fahrenheit conversion therefore adds an offset for positions and only rescales changes. The role tells shift which operand is a position and which is a change.",
    3: "A hue measurement could replace ? on a chromatic surface and make its gap computable. Under this domain's rule, gray instead has no applicable hue: substituting a measured number contradicts the model. To assign gray a numerical hue, I would have to revise the domain's applicability rule, not merely fill in missing data.",
    4: "Unresolved means the evidence still permits at least one sweet and one non-sweet value, as [5,7] does. Inconsistent means the accepted constraints have no value in common, as [5,7] and {4} do. Refinement creates a new intersection while retaining the original description, so we can inspect the information change without claiming that the item physically changed.",
    5: "A blue size-2 point is in red-or-small because the small branch suffices, but not in red-small because it fails red. Projecting red-small onto extent drops the color condition and keeps size ≤ 3. The projected boundary admits more possible colors; the object's recorded color stays blue.",
    6: "is-a uses the attributed bird or penguin claims and parent paths. assess needs a declared region for membership, which is unavailable here. expect uses defaults and observations: a penguin default or observed flightlessness can defeat the bird expectation of flight. Neither supplies a geometric bird boundary nor deletes the existing bird claim.",
    7: "A has gaps (0,8), B has gaps (5,0). Equal domain weights give distances 8 and 5; taste weight 3 gives 8 and 15. The reversal changes the comparison context, not the observations. Membership would need a supplied category boundary; choosing an item would need a supplied choice policy rather than an assumption that nearer means preferred.",
    8: "Requiring six months changes the reference used to specialize the relation into a property. Learning that the existing four-month criterion holds refines the reserve interval from [3,5] to [4,5]. One changes the standard, the other the information about the same reserve. Neither reports a deposit, expenditure or other change in the world.",
    9: "Unknown no-loss evidence leaves a premise missing. Height is unimplemented because the geometry-based computation is absent. Converting the prediction record is unsupported because conversion accepts a quantity, not this record. A real transfer claim needs evidence that it occurred; checking its predicted result needs a new observation of the resulting amount.",
    10: "Income code 20 selects an ordered bracket; dividing it by another code does not divide incomes. The hours codebook explicitly decodes its observation to a ratio quantity, so conversion to minutes is licensed. category constructs a comparison value without attributing it to anyone, whereas observation preserves a source report and its code or missingness reason.",
    11: "The model supplies a reserve quantity, a comparison and two meaningful alternatives. Five being at least four makes the comparison true, but does not say the person uses that threshold. A policy would connect judgments to options; a selected report would attribute adoption. Neither is supplied, so resolution remains unknown even after the quantity changes.",
    12: "The belief query retains an occurrence inside the visitor's attributed belief. The selected query retrieves reported adoption, and response computes a prescription from a supplied cue. Their meanings differ from an outer occurrence report. We can retain adoption while its reasoning is unknown, and make a commitment inactive without rewriting that adoption or inventing an event.",
    13: "Six is a duration in months, 3/4 is the probability assigned to that state, and 0.9 is a valuation weight attached to a consideration. Five months is between the range bounds 4 and 6, but the finite support lists only the two endpoints. Possibility, probability and importance require separate declarations because none determines the others.",
    14: "For critical, the first comparison is equal and selects immediate. For routine, both comparisons are less and both equality tests fail, so otherwise selects standard. For ?, the first comparison is unknown and resolution stops: skipping it would pretend it was false. These computations neither report that someone adopted the option nor that an action occurred.",
}
