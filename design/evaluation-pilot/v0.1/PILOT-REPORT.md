# Evaluation pilot v0.1: the seven steps run on 12 records

2026-09-24 · Foundation v1.0 · local-literature-v1 · inventory v0.6 · DSL decision-v0.2
(unchanged: all 14 files pinned in `theory-coverage/FROZEN-BASELINE.json` match their hashes).

## The numbers first

| What was measured | Result |
|---|---|
| Records run through all seven steps | 12 (the inventory's own 11 "concrete checks" + TD-P195) |
| Meaning items checked against the book | 66 (5–7 per record, written before any program) |
| Items **both judges** marked kept, translator given the program **with its names** | **32 of 66 (48%)** |
| Items **both judges** marked kept, translator given the **same program with names replaced by tokens** | **4 of 66 (6%)** |
| Judge agreement on the 132 marks (kept / changed / missing) | 112 of 132 (85%); κ = 0.73 |
| Claims invented by a translator (either judge) | 2 of 24 translations |
| Results the source computes or concludes, across the 12 records | 26 |
| … produced by the program **and** changed when their premises changed | 10 |
| … partly produced | 3 |
| … produced but **copied**: they survived deletion of the premise they depend on | 2 |
| … not producible in the frozen language | 8 |
| … present only as a text string / meaning changed | 2 / 1 |

What the two meaning rows mean: the same 12 programs were translated back to English twice, by
translators who never saw the book. One copy kept the programs' names ("smear", "loved-vase",
"Chamber"); in the other every name and string was replaced by n1, n2, s1 …. Both copies run
identically (same status on every query). **The difference, 48% against 6%, is meaning that
lived in the names and strings, not in the language's structure or its definitions.** Even with
the names, half the book's meaning items did not come back.

## One record end to end: TD-P195

**Book (Baron p.173).** "A patient has a .8 probability of Chamber-of-Commerce disease and a .2
probability of Elks disease … A tetherscopic examination yields a positive result in 90% of
patients with Chamber-of-Commerce disease and in 20% of patients without it … An intraocular
smear yields a positive result in 90% of patients with Elks disease and in 10% of those without
it. If you could do only one of these tests, which would it be?" The book: the smear is better,
because a negative smear can be read as indicating Chamber, with a 10% false-positive rate
against tetherscopy's 20%.

**Step 1, requirement (written first, hashed in `LOCK-step1.sha256`).** Six meaning items, and
three expected results:
- r1: the smear is better;
- r2: the book's reason, 10% against 20%;
- r3: the reviewer's accuracy check, .90 against .88.

The inventory record could not be used as it stood: its `question` field was the conclusion.

**Step 2, program.**
- The language holds the rates and the prior.
- Computing the 10% as 1 − .9 works (`gap` → 0.1), but the result is typed as a *difference*,
  and `compare` refuses to set it against a stated rate: "Expected value, received difference".
- The decision therefore cannot resolve.
- Conditioning the prior on test results is unsupported.

**Step 5, execution.**
- r1–r3 are not produced: a language gap.
- A wrong-reason variant (probe w1) compares the *stored* P(positive smear | Chamber) = .1, a
  different premise that happens to have the same value, and returns "smear". A check that
  looked only at the final answer would have passed it.

**Steps 3 and 6, back-translation and judges.**
- Named program: 3 of 6 items kept (both judges).
- Scrambled program: 2 of 6.
- Both translations reported the failure honestly, and neither invented a conclusion.

**Verdict.** Representation partial; execution not met, because of a language gap. The cause is
not extraction and not translation: the language cannot turn "1 minus a rate" back into a rate.

## Per record

| Record | Kept, named (J1/J2) | Kept, scrambled (J1/J2) | Execution (derived / partly / copied / gap / text or changed) | Main loss |
|---|---|---|---|---|
| DQ-P01 house frame | 2/2 of 6 | 0/1 of 6 | no computation required | A couple cannot select; the joint decision became two individual selections. Named translator made "within 10 miles" a requirement (invented). |
| RWC-P45 Linda | 3/3 of 5 | 1/1 of 5 | 1 / 1 / 0 / 0 / 0 | Region inclusion computed; probability order unsupported on regions |
| TD-P03 crossword | 2/3 of 5 | 1/2 of 5 | no computation required | No generic action: "do the crossword" exists only as an option name |
| TD-P05 four cards | 5/5 of 6 | 0/0 of 6 | 2 / 0 / 0 / 0 / 0 | Rule written out 8 times; no reusable conditional |
| TD-P08 Z ray | 4/4 of 7 | 0/0 of 7 | 0 / 0 / 2 / 0 / 1 | Test values 0 and .1 are assembled from typed-in numbers; they survive deleting the threshold |
| TD-P12 burglary | 3/4 of 5 | 0/1 of 5 | 2 / 1 / 0 / 0 / 0 | Δprobability × D cannot be written |
| TD-P195 two tests | 3/3 of 6 | 2/2 of 6 | 0 / 0 / 0 / 3 / 0 | Complement of a rate is not a rate; no conditioning |
| TD-P327 $6 million | 3/4 of 4 | 0/1 of 4 | 1 / 0 / 0 / 0 / 1 changed | A policy must end in a choice, so "not necessarily wrong" became "choose the procedure" |
| TD-P441 personal rules | 2/2 of 5 | 0/0 of 5 | no computation required | The rule "at most three beers" cannot be written |
| TD-P443 dinners, coupons, candy | 0/0 of 5 | 0/0 of 5 | 0 / 1 / 0 / 3 / 0 | A group's reported choice cannot be stated; counts from subtraction cannot be compared with counts |
| TD-P453 risk A vs B | 3/4 of 6 | 0/0 of 6 | 3 / 0 / 0 / 0 / 1 | Best source fit; the "unbiased best guess" condition is only a string |
| TD-P465 two vases | 3/3 of 6 | 0/1 of 6 | 1 / 0 / 0 / 2 / 0 | "Most subjects insured the loved vase" cannot be stated (group) |

## Language findings (frozen decision-v0.2; recorded, not repaired)

1. **Arithmetic results change type.** 1 − p and 25 − 13 come back as differences and cannot
   be compared with rates or counts (TD-P195, TD-P443). There is no multiplication or
   conditioning, so expected values are assembled from typed-in numbers (TD-P08, TD-P12,
   TD-P195).
2. **Groups cannot choose or prefer.** `selected` and `prefer` accept a person only. So "most
   subjects chose X" and a couple's joint decision cannot be written (TD-P443, TD-P465, DQ-P01).
3. **A policy must end in a choice.** "Permitted but not required" becomes a selected option
   (TD-P327).
4. **Policy tests cannot read their own decision's definitions.** They run in the outer scope
   while the decision is being built. Workaround used here: a separate content-only decision.
5. **No reusable rule or generic action.** A conditional is copied into every use (TD-P05).
   Activities like "do the crossword" or "a fourth beer" have no constructor, so their meaning
   sits in the option name. This is why they vanish when the names are scrambled.
6. **Assumptions are strings.** "Assumes unbiased best guesses" (TD-P453) and the source's
   reasons live in `basis` text. The translator can read them; nothing in the program depends
   on them.

## What the pilot taught about the evaluation procedure

- **Step 1 needs the book, not the inventory record.**
  - 3 of 12 records had to be rewritten from the source before requirements could be stated:
    - TD-P195's question was its answer.
    - TD-P441 left out the three responses to a violation.
    - RWC-P45's question was a paraphrase.
  - TD-P443 bundles three studies in one record.
- **The name-scrambling check is decisive and cheap.** It is what exposed that almost all
  recoverable meaning was carried by names. Leak found: six words that are also language
  keywords ("distance", "one", "probability", "proportion", "test", "possible") were not
  scrambled.
- **The premise-deletion check works.** It separated the TD-P08 numbers that match the book but
  are copied from TD-P453's, which are derived. Without it, TD-P08 would pass.
- **Two judges are usable.**
  - They disagreed on 20 of 132 marks. 16 of those were neighbouring categories (changed against
    kept or against missing), and 4 were kept against missing, all on scrambled translations.
  - "Partial" still needs a rule. Judge 1 marked partly-kept items "changed", and judge 2
    sometimes marked them "kept".
- **Cost of the run:**
  - Translations took about 7–8 minutes per 12 programs.
  - The judges took 4 and 29 minutes.
  - Writing the programs, with their failed attempts, took most of the work.
- **Same-author limits.** The requirements, programs and execution check are mine (Claude).
  The translators (Sonnet) and judges (Opus, Sonnet) are separate agents that only saw their
  inputs, but they are the same model family.

## Files

`requirements.json` (step 1) · `LOCK-step1.sha256` · `programs/` and `programs-scrambled/`
(step 2) · `back-translations/named|scrambled/` (step 3) · `probes.json` and `runs/`
(step 4) · `execution-check.json` (step 5) · `judging/` (packets, judge-1.json, judge-2.json)
and `judging-key.json` (step 6) · `pilot.py` (re-runs steps 2, 4 and the scrambling:
`python3 design/evaluation-pilot/v0.1/pilot.py all`) · `source/` (book passages used).
