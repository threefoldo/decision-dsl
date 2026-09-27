# Decision search DSL · grammar v0.1

**2026-09-26 · under [Foundation v2.4](../../../FOUNDATION-v2.4.md).** A program states a decision: the options,
what is known about the person, their group and the things involved, which library rules to try, how to answer,
and what to predict. The rules themselves are written in a library, in the same language. The interpreter
(`search.rkt`) contains no rule. DSL v0.2 (`../decision-v0.2`) is unchanged.

```sh
racket lib/representation/search-v0.1/run.rkt < program.dsl     # prints what the program concludes, as JSON
```

**Where the design comes from.** v0.1 is derived from the ten programs of
[verification batch 01](../../../learning/notebooks/decision-dsl/batch-01/README.md) and from
[rewriting their rules in the DSL](../../../learning/notebooks/decision-dsl/batch-01/RULES-IN-DSL.md). Run on
those ten programs, it gives the same answer as the original hard-coded rules for all 100 rule answers.

## A program

```racket
(decision odd-one-out
  (uses everyday-v1)
  (asks "Which object is the least similar to the other two?")
  (options squirrel mulch calculator)
  (thing squirrel   (kind animal) (living yes) (natural yes) (powered no)  (place outdoors))
  (thing mulch      (kind garden-material) (living no) (natural yes) (powered no) (place outdoors))
  (thing calculator (kind device) (living no)  (natural no)  (powered yes) (place office))
  (group "the other 61 people shown the same three objects"
    (picked calculator 53) (picked squirrel 8) (picked mulch 0))
  (try least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
```

| Clause | Meaning |
|---|---|
| `(uses LIBRARY)` | The library whose rules, measures and meanings the program may use: `library/LIBRARY.dsl` |
| `(asks "…")` | The question as it was put to the person |
| `(options O …)` or `(options on-scale (V LABEL) …)` | The choices; on a scale they are ordered values with their labels |
| `(person (FIELD VALUE) …)` | What is known about the person deciding |
| `(thing NAME (FIELD VALUE) …)` | Anything else the decision involves: objects, statements, cards. NAME is a symbol or a string. |
| `(group "DESCRIPTION" [(by FIELD …)] [(about ITEM)] (people N) (share OPTION FRACTION) …)` | What people like this person chose. `(picked OPTION COUNT)` may replace `people` and `share`. `by` lists what defines the group; `about` ties it to one predicted item. |
| `(population (FIELD VALUE …) …)` | Facts about everyone surveyed, such as the middle income bracket |
| `(check A RELATION B)` | A pair the person answered, used to test a meaning relation |
| `(events from FILE under KEY ordered-by FIELD choice-in FIELD)` | Earlier events in order, read from a data file, with the field that records each choice |
| `(reads (WORD ARG …) as EXPRESSION)` | This program's reading of a vague word defined in the library |
| `(try RULE …)` | The library rules to try, in order |
| `(answer-with POLICY)` | How the rules' answers become the program's answer |
| `(predict WHAT)` | `once`; `(each trial from A to B)`, which sees only earlier events each time; or `(each item in X …)`, where an item that is a list is also its own options |

**Every clause, operation, rule and policy is checked.** An unknown one rejects the program with its name. It is
never passed through as text. A misspelled clause `optoins`, an unknown rule `least-shared-feature`, an unknown policy, or a meaning
that the library does not define all stop the program.

## A library

A library holds three kinds of definition, all written in the DSL:

```racket
(measure (average-net d)                          ; a named quantity
  (average (net t) for t in (draws-from d)))

(meaning (big-loss t)                             ; a vague word; a program may re-read it with (reads ...)
  (more-than (the lost of t) (times 2 (usual-win (the deck of t)))))

(rule stay-after-a-gain-switch-after-a-loss       ; a rule: plain words, when it applies, and its answer
  (says "Repeat the last deck after a net gain; after a net loss, move to the other deck with the best average so far.")
  (needs (latest (earlier events)))
  (answer (with (last-draw (latest (earlier events)))
            (if (at-least (net last-draw) 0)
                (the deck of last-draw)
                (the option with the most (average-net option)
                     among (options except (the deck of last-draw))
                     breaking ties by listed order)))))
```

A rule applies only when everything in `needs` has a value. Otherwise it gives no answer and says so.

## Operations

| Group | Forms |
|---|---|
| **Read** | `(the FIELD of X)` · `(the share of OPTION in GROUP)` · `(largest share in GROUP)` · `(options)` · `(options except X)` · `(option number N)` · `(last option)` · `(earlier events)` · `(latest LIST)` · `(fields of X)` · `(all check)` · `(all group)` · the names `person`, `population`, `item`, `the-group`, `the-scale` |
| **Compare, calculate** | `is` · `more-than` · `less-than` · `at-least` · `at-most` · `minus` · `plus` · `times` · `distance` · `both` · `either` · `not` |
| **Collections** | `(those x in L where C)` · `(count x in L where C)` · `(any …)` · `(none …)` · `(total E for x in L)` · `(average E for x in L)` |
| **Choose** | `(the option with the most\|least SCORE [among L] [otherwise-among L] [breaking ties by listed order])`: equal best scores are a tie, unless the rule says how to break it |
| **Scales and meaning relations** | `(position-of X in L)` · `(one-step earlier-than\|later-than X)` along the options · `(mirror R on the-scale)` |
| **Conditions, naming** | `if` · `(cond (C E) … (otherwise E))` · `(with (NAME E) BODY)` |
| **Composition** | `(result-of RULE)`: another rule's answer · `(applies WORD ARG …)`: a vague word under the program's reading, else the library's |

A **record** is anything with named fields: the person, the population, a thing, an event, a group
(`name`, `people`, `by`, `about`) or a check (`first`, `relation`, `second`). `(the FIELD of X)` reads any of
them. X may be the record, or the name of a thing.

## Answer policies

| Policy | Answer |
|---|---|
| `(first-rule-that-answers)` | The first rule, in the order of `try`, that gives a single answer. The order is a stated priority. |
| `(agreeing-rules)` | The answer every answering rule gives; if they differ, **conflict**, naming each rule's answer |
| `(the-rule-that-best-replays trials A to B)` | The rule that best reproduces events A–B, each from earlier events only. It is chosen before the predicted events. |
| `(most-detailed-group-first reporting conflicts)` | `side-with-the-group` for each group. The groups defined by the most fields answer first. If groups at the same level disagree, the answer is **conflict**, not the one listed first. |
| `(if CONDITION RULE RULE)` | One rule or the other, depending on a condition, usually a meaning the program may re-read |

A **conflict** or a **tie** is an answer in its own right: the program reports it with the options involved and
does not guess.

## Output

For every predicted decision, the interpreter reports:
- each rule's answer, its plain-words statement, and a **trace**: the scores it compared and the values it named;
- the program's answer and the policy that chose it.

The interpreter never receives the outcome. Comparing with what the person did is a separate step.

## Decisions made in v0.1

| Question | v0.1 | Why |
|---|---|---|
| How is data read? | One field access, `(the FIELD of X)`, over records, plus a few named collections | Replaces 18 data-specific lookups used in the rule rewrite |
| How is what to predict stated? | `predict once`, `each trial`, `each item` | Replaces three kind-specific setups in the interpreter |
| Can a rule weight features? | Yes: `features-in-common` uses the meaning `weight`, which defaults to 1 and which a program may re-read | Makes salience expressible (batch-01 sample 03) without changing any batch-01 answer |
| Is a threshold part of a rule? | It is a meaning, such as `answers-follow-meanings` (3 of 4 checks), so a program can re-read it | Keeps the threshold visible and replaceable (sample 10) |
| Does rule order carry meaning? | Yes. `first-rule-that-answers` treats the order of `try` as a stated priority; `agreeing-rules` is available when there is no basis for one | Sample 08 showed the order decides the answer |
| Can a tie be broken silently? | No. A rule must say `breaking ties by listed order` | Three hard-coded rules did this silently |

The batch-01 programs keep the values fixed before their outcomes were read: equal weights, the 3-of-4 threshold,
and their rule order. The only answer that changed is sample 07's: it is now a reported conflict, a policy chosen
after seeing that sample's miss. It is therefore to be tested on new samples, not counted here.

## Not in v0.1

- **Search over readings and rules.** v0.1 runs the rules a program lists. Foundation v2.4's search (the person's
  facts first, then the group, then the population, until a combination reaches the choice) is the next layer.
- **Hard and soft limits, and reasons for and against,** as the search-v2.4 notebooks sketched them.
- **Sourced library entries.** `everyday-v1` is illustrative and not yet taken from the three books.
- **Time and revision.** A later fact replacing an earlier one is not yet a form.
