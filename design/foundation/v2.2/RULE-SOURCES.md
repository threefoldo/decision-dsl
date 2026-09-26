# Rules are selected, not invented during reconstruction

2026-09-25 · amends [Foundation v2.1](../../../FOUNDATION-v2.1.md) ·
[Foundation v2.2](../../../FOUNDATION-v2.2.md)

## Requirement

The user clarified that a rule such as `affordable` must come from the library or supplied
personal preferences. Otherwise the generator could invent an unlimited number of explanations
for any selection.

Given context, an observed selection, a declared library and supplied personal preferences,
construct a process by **selecting, binding and composing available elements**. Do not introduce
new rule definitions, operations, exceptions or personal preferences during that search.

Each use records its source: a versioned library entry or an attributed preference in the supplied
evidence. The generator may hypothesize that the person used an available general rule; this is
different from claiming that the person explicitly stated it. Extracting an explicit preference
from text is permitted; inventing one from the observed choice and treating it as supplied is not.

Composition uses declared library operations. Freeze limits on size, nesting and repetition, and
the finite permitted parameter choices. A fixed vocabulary alone still permits indefinitely long
programs unless composition is bounded. Parameters bind to source facts, supplied preferences or
the library's declared values; a new threshold cannot be chosen merely because it produces the answer.

If a required item is unavailable, report a library, preference or binding gap. Proposing and
reviewing a new library entry is separate work; freeze a new version before using it in a later run.

## The corrected apartment example

This is a requirements illustration. The entries below are assumed inputs for this example;
they are **not claims that these APIs are implemented in DSL v0.2**, and this release creates no
new executable library entries.

The context supplies two apartments: A costs 1,500 per month with a 45-minute commute; B costs
1,800 with a 15-minute commute. The person states a maximum rent of 1,900 and selects B.

| Available element | Source before reconstruction | Fixed meaning |
|---|---|---|
| `affordable(option, limit)` | Declared example library | Monthly rent does not exceed the supplied monthly limit |
| `prefer_shorter_commute(options)` | Declared example library | Return the alternatives with minimum commute duration |
| `filter(options, predicate)` | Declared example library | Retain alternatives satisfying the predicate |
| `select_unique_or_unresolved(options)` | Declared example library | Select the sole remaining option; report empty or tied sets as unresolved |
| `maximum_rent = 1900` | Supplied personal constraint | The stated maximum monthly rent |

The generator can propose the following composition. This is a requirements sketch, not new grammar:

```text
use library affordable, filter, prefer_shorter_commute, select_unique_or_unresolved
bind limit <- personal_preferences.maximum_rent

eligible <- filter(context.apartments, affordable(limit))
best     <- prefer_shorter_commute(eligible)
result   <- select_unique_or_unresolved(best)
```

Nothing here defines `affordable` or invents a commuting preference. The hypothesis is that this
person's choice followed the available shorter-commute rule after the affordability filter.
The budget value comes from the supplied preference, not from fitting the selection.
Choosing and ordering those rules is the generated contribution. If the personal evidence instead
states that lower rent takes priority, this proposed composition must respect that constraint.

Forward execution retains both apartments, compares 15 minutes with 45 minutes, and selects B.
Raising B's rent to 2,000 makes it ineligible and yields A; equalizing the commutes leaves a tie.
These are the program's implications, not observed human responses.

If the library lacks `prefer_shorter_commute` and the person supplies no corresponding preference,
the generator cannot add it to rescue this explanation. It may search other permitted compositions
or report that no admissible candidate was found within the declared search budget. That report
does not prove impossibility unless the finite permitted space was exhaustively checked.

## Evaluation and preservation

Rule provenance and admissible bindings are validity checks before selection-fit or withheld-result
scores. A successful result does not waive them. V2.1's build/check distinction and its result-based
evaluation remain; plausibility and readable explanations remain diagnostics under that version's
contract. The earlier v2.0 guidance is aligned accordingly in the active design and evaluation pages.

V1.0, v2.0 and v2.1 foundation snapshots, source data, runtime, notebooks and experiment records are
preserved. The [manifest](MANIFEST.json) and [verification](VERIFICATION.json) record this documentation
amendment; no reconstruction experiment or library implementation is claimed.
