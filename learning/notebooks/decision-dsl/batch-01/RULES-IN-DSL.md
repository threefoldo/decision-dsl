# The batch-01 rules, written in the DSL

2026-09-26 · a test before designing the grammar: can the rules that were hard-coded in Racket
(`batch-dsl.rkt`) be written in the DSL itself, with a small set of operations, and still give the same answers?

## Result

- **All 100 rule answers are identical.** The comparison covers every rule tried, in every decision, in all ten
  samples: the hard-coded version (`batch-dsl.rkt` on `programs/`) against the DSL version (`rule-dsl.rkt`,
  `library/everyday-v1.dsl`, `programs-v2/`). The replay scores that choose a rule for the card decks are also
  identical: 3, 2 and 2 of 10 for both participants.
- **The interpreter contains no rule.** `rule-dsl.rkt` knows only operations, how to set up decisions, and four ways
  of combining rules. Every rule, quantity and meaning is text in `library/everyday-v1.dsl`.
- **Unknown names reject the program.** A misspelled rule, policy or clause is refused instead of ignored.
- **One program answer changed, deliberately.** Sample 07 now reports *conflict: same region and income says Biden;
  same region and religion says Trump* instead of picking by the order the groups were listed. This change was
  prompted by that sample's miss, so it counts as a design decision to test in batch 2, not as a result.

## What the library contains

| Kind of definition | Count | Examples |
|---|---:|---|
| **Rule**: gives an answer, with a plain-words `says` | 8 | `least-shared-features`, `side-with-the-group`, `stay-after-a-gain-switch-after-a-loss`, `use-the-related-statement` |
| **Measure**: a named quantity | 5 | `net`, `draws-from`, `average-net`, `usual-win`, `features-in-common` |
| **Meaning** of a vague word, which a program may re-read | 3 | `big-loss`, `most-people-like-me`, `answered-as-opposites` |

The 11 hard-coded rules became 8. The four "side with the group" rules, one per decision kind, are one rule once
group information has a single shape: a share per option. Pick counts are converted to shares.

**One rule, in words and in the DSL:**

> *Repeat the last deck after a net gain; after a net loss, move to the other deck with the best average so far.*

```racket
(answer (if (at-least (net (last-trial)) 0)
            (the deck of (last-trial))
            (the option with the most (average-net option)
                 among (other-options (the deck of (last-trial)))
                 breaking ties by listed order)))
```

## The operations

The library uses 39 operation names. Grouped by what they do:

| Group | Operations | Count |
|---|---|---:|
| Compare and calculate | `is`, `more-than`, `at-least`, `at-most`, `minus`, `times`, `distance` | 7 |
| Collections | `those … where`, `count … where`, `none … where`, `total … for`, `average … for` | 5 |
| Choose | `the option with the most/least …` (`among`, `otherwise-among`, `breaking ties by listed order`) | 1 |
| Ordered scales and meaning relations | `position-of`, `one-step`, `mirror` | 3 |
| Conditions and naming | `if`, `cond … otherwise`, `with` | 3 |
| Composition | `result-of` another rule; `applies` a vague word under the program's reading | 2 |
| **Reasoning operations** | | **21** |
| Look up data | `the … of`, `fact`, `population`, `share-of`, `people-in`, `earlier-trials`, `last-trial`, `options`, `other-options`, `tried-options`, `option-number`, `last-option`, `features`, `rating-of`, `relation-of`, `partner-of`, `first-of`, `second-of` | 18 |

The reasoning operations are few and general. **The lookups are the problem**: most of them are specific to one
kind of data (trials, statements, groups). They should become one field access, `(the FIELD of X)`, over a few named
collections. `tried-options`, for example, is definable as a measure from `draws-from`.

## What the rewrite made visible

1. **Hidden tie-breaks.** In Racket, three card-deck rules silently took the first deck in the list when two were
   equal. In the DSL a rule must say `breaking ties by listed order`, so the choice is on the page. Codex's design
   draft asks for exactly this: no hidden tie-break (`design/search-v2.4/PROPOSAL.md`, §5).
2. **Three kinds of definition, not one.** Rules alone are not enough. They need named quantities (measures) and
   meanings of vague words that a program can re-read, as the card program does for "big loss".
3. **Rules use other rules.** `compare-with-own-past` starts from the answer of `side-with-the-group`.
4. **Answer policies are four combinators:**
   - `first-rule-that-answers`;
   - `the-rule-that-best-replays trials A to B`;
   - `most-detailed-group-first reporting conflicts`;
   - `if CONDITION RULE RULE`.
5. **Still shaped by decision kind.** The interpreter sets up decisions three ways: a trial series, statements on a
   scale, and single choices. The grammar needs one form for "the decisions this program predicts".

## Deliberately not changed

These came from misses in batch 01. Changing them now would fit these ten answers:
- **Salience:** odd-one-out features are all weighted equally (sample 03).
- **Rule order:** "most specific first" chose the wrong rule in sample 08.
- **Fallback threshold:** "at least 3 of 4 checks" moved sample 10 to the weaker rule.

They are grammar questions — whether and how a rule can state a weight, an order, or a threshold — to decide
before batch 2 is read.
