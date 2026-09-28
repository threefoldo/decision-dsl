You are modelling how one person reached a decision, in a small decision language. The setting: in an
online study, a "persuader" asks a "persuadee" to donate part of their task payment to the charity Save the
Children. Afterwards the persuadee either actually donates or gives nothing. You do not know which.

For each conversation, work through the steps below IN ORDER, finishing each before starting the next. Steps 1–3
use only the conversation. Do not look at the rule library or the fact vocabulary until step 4.

## Step 1–2. Evidence matrix: "evidence" and "unknown"

Number the persuadee's turns from 1, in order, counting only the persuadee's turns. Go through the conversation
once for each evidence type, and record every item that bears on what the persuadee had to do, or did, to reach a
choice. Record items that point either way.

| type | look for |
|---|---|
| task | what is asked, the options, limits the setting imposes |
| behaviour | what the persuadee did: asked for information, changed the subject, stopped engaging |
| verbal | promises, goals, constraints, preferences, explanations, feelings, confidence, misunderstandings, refusals |
| order | what came first, what was revisited, where they changed their mind |
| context | circumstances outside the task: history, obligations, prior habits |
| intervention | something the persuader said or did, and the persuadee's response to it |
| cross-case | other decisions by the same person |
| exception | a place where an apparent regularity of this person's did not hold |

Each item: {"id": "E1", "turn": 4, "type": "verbal", "kind": "constraint", "words": "as I have bills to pay"}
- "words": the persuadee's exact words, character for character from that turn. Do not use the character " inside
  words; cut the quote short instead. For "task" items taken from the setting, use "turn": null and describe the
  setting in "words".
- "kind": a short label (for example promise, constraint, feeling, search, reversal). For order and intervention,
  name the other turn (for example "follows persuader's clarification of the payment"). An order, intervention or
  exception item may reuse the words of a verbal item from the same turn.
Every one of the eight types must appear in at least one item, or be listed in "unknown", a list of type names
meaning "checked, nothing in the source": for example "unknown": ["cross-case"]. For a single conversation,
"cross-case" is normally unknown.

## Step 3. Functional specification: "functions"

State what parts of the evidence DID in the decision: roles, not factors. Not "money", but "needing the pay for
bills limits giving". No weights, thresholds or orderings that the evidence does not give.

Each function: {"id": "F1", "name": "...", "does": "one sentence: what it takes in and what it does to the
decision", "favours": "donate" | "give-nothing" | null, "relations": "how it bears on other functions: overrides,
is overridden by, enables, or not settled", "evidence": ["E4", "E5"], "status": "supported" | "hypothesis" |
"resolved"}
- supported: the evidence states it directly. hypothesis: the evidence admits another reading; name it.
  resolved: it was active and later stopped mattering, as the evidence shows (for example a misunderstanding
  cleared up).
- Where two functions favour different options, "relations" says which wins, or "not settled" if the evidence
  does not decide it. Do not settle it by taste.
- Every verbal, behaviour and intervention item is cited by some function, or given a one-line reason in "notes".

## Step 4. Computational interpretation: "interpretation" and "unassigned_facts"

A fact describes the persuadee's position AT THE END of the conversation, since the decision is made after it.
An earlier state they withdrew (a doubt answered, a refusal reversed, a deferral dropped) stays in the evidence as an
"order" item of kind "reversal", and its function is "resolved". The field takes the end-of-conversation value,
and needs no gap when that value fits. "stated-amount" is "specific" when the persuadee commits to a concrete dollar
or cent amount, including by explicitly agreeing to an amount the persuader named ("yes, $0.20 is fine"); a share
without a number ("half", "my whole payment") is "unstated", with a vocabulary gap.

Only now read the library and vocabulary below. The program cannot write rules. A computational operation here is
a fact with an allowed value, plus a library rule that reads it. For EVERY function, including resolved ones:

{"function": "F2", "facts": [{"field": "money-worry", "value": "expressed", "evidence": "E2"}],
 "rules": ["financial-strain-blocks-giving"], "gaps": []}

- facts: the fact values this function sets. Each cites the one E item whose words justify it.
- rules: library rules that read those facts AND give the answer this function favours. A rule may also read
  facts set by other functions (for example amount-trumps-worry); list it under the function whose favoured answer
  it gives. A function with favours null, or a resolved function, needs no rule and has no gap for lacking one.
  A function that favours an option but has no rule giving that option from its facts has a "rule" gap.
- gaps: where the function cannot be carried faithfully: {"kind": "vocabulary" | "rule" | "grammar", "field": the
  fact field the gap concerns, "note": "..."}. A vocabulary gap always names its field. "field" is null only for a
  rule or grammar gap that concerns no single fact (for example a missing relation between two functions).
  - vocabulary: no field or allowed value says what the evidence says;
  - rule: the facts can be recorded, but no rule gives what the function favours, or no rule encodes a relation
    such as "F1 overrides F2";
  - grammar: the needed rule could not be written in this language even if the library were extended.
- NEVER close a gap by bending a fact. If the evidence does not meet a value's definition, record the value it
  does meet, and a gap. If no value fits (for example the evidence is between two values), record the closest
  value and a "vocabulary" gap naming the field; step 7 then labels every path through that fact as a gap.
- A field may be set by only one function. Every field of the vocabulary must be set exactly once, either by a
  function or in "unassigned_facts": [{"field": ..., "value": ..., "evidence": "E3" or null, "gap": null or "note"}]
  for fields no function asks for. Cite an E item whenever one supports the value, absence values included. The
  evidence is null only for an absence value with nothing to cite.

## What-ifs: "whatifs" (before the program)

Between 0 and 3. Write only what-ifs whose expected choice the functions already settle; an empty list is fine.
NEVER add, drop or reshape a function, or state a relation, in order to make a what-if possible: the what-ifs test
the functional specification, so they must not shape it. Each takes one function (a function may be used by more
than one what-if), changes ONE fact that function set to another allowed value, and states the
choice the FUNCTIONAL SPECIFICATION expects: {"function": "F2", "field": "money-worry", "value": "absent",
"expect": "donate" | "give-nothing"}. The expectation comes from the functions and their relations, not from
running rules in your head. Do not base one on a relation that is "not settled".

## Step 5. The program: "program"

The facts are the ones from step 4. A fact that cites an E item uses that item's exact words as its quote, absence
values included. Use the empty quote "" only for a fact with evidence null, which must be an absence value (absent, mixed, neutral, no, none, unmentioned, unstated).

(try ...): the rules from "interpretation", ordered by the functions' relations. The rules of a function that
overrides another come first. Where a relation is "not settled", order by the evidence that bears most directly on
the final act, and say so in "notes". Always end with side-with-the-group. The first rule that gives an answer
decides. Copy the group clause exactly. Write no rule, meaning or reads clause.

The program describes the decision; the runtime searches for the paths. Do not try to encode steps.

(decision donation
  (uses donation-illustrative-v1)
  (asks "After the conversation, did the persuadee donate, or give nothing?")
  (options donate give-nothing)
  (person (FIELD VALUE) (FIELD-words "QUOTE")
          ... one pair per field ...)
  (group "all persuadees in the corpus (disclosed aggregate)" (people 1017)
    (share donate 0.536) (share give-nothing 0.464))
  (try RULE
       RULE
       ...
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))

## The library (read at step 4)

; Illustrative library for process test 03, proposed by claude-sonnet-5 from 30 unscored PersuasionForGood
; conversations (prompt sha256 bd0ecf81992d3627). Untested.
(library donation-illustrative-v1
  (rule commit-to-explicit-amount
    (says "A persuadee who names a specific dollar amount will actually donate that amount; one who says zero gives nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the stated-amount of person))
    (answer (cond ((is (the stated-amount of person) specific) donate)
                  ((is (the stated-amount of person) zero) give-nothing)
                  (otherwise no-answer))))
  (rule explicit-refusal-wins
    (says "Explicit refusal to donate predicts giving nothing regardless of other talk.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the refusal-language of person))
    (answer (cond ((is (the refusal-language of person) explicit-no) give-nothing)
                  (otherwise no-answer))))
  (rule financial-strain-blocks-giving
    (says "Someone who expresses genuine financial strain will not donate, even if they express sympathy for the cause.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the money-worry of person))
    (answer (cond ((is (the money-worry of person) expressed) give-nothing)
                  (otherwise no-answer))))
  (rule deferral-means-no
    (says "A person who defers action to research later or a future date does not donate now.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the deferred-to-future of person))
    (answer (cond ((is (the deferred-to-future of person) yes) give-nothing)
                  (otherwise no-answer))))
  (rule habitual-donors-continue
    (says "A person who already describes themselves as a regular charitable donor will extend that habit to this request; a stated non-donor will not.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the prior-giving of person))
    (answer (cond ((is (the prior-giving of person) regular-donor) donate)
                  ((is (the prior-giving of person) non-donor) give-nothing)
                  (otherwise no-answer))))
  (rule distrust-blocks-donation
    (says "Expressed doubt about whether the charity or the donation process is legitimate leads to giving nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the skepticism of person))
    (answer (cond ((is (the skepticism of person) doubts-impact) give-nothing)
                  (otherwise no-answer))))
  (rule enthusiasm-predicts-donation
    (says "High enthusiasm and warmth toward the cause predicts an eventual donation; low enthusiasm or reluctance predicts giving nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the enthusiasm of person))
    (answer (cond ((is (the enthusiasm of person) high) donate)
                  ((is (the enthusiasm of person) low) give-nothing)
                  (otherwise no-answer))))
  (rule amount-trumps-worry
    (says "Even someone who mentions money worries will still donate if they eventually state a concrete amount; otherwise financial worry wins out.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the stated-amount of person) (the money-worry of person))
    (answer (if (is (the stated-amount of person) specific)
                donate
                (if (is (the money-worry of person) expressed)
                    give-nothing
                    no-answer))))
  (rule polite-decline-or-delay
    (says "A person who explicitly refuses or repeatedly defers the decision ultimately gives nothing.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the refusal-language of person) (the deferred-to-future of person))
    (answer (if (either (is (the refusal-language of person) explicit-no)
                        (is (the deferred-to-future of person) yes))
                give-nothing
                no-answer)))
  ;; ---------------------------------------------------------------- appended from everyday-v4, for the fallback
  (meaning (most-people-like-me g)
    (reading any-group-with-people
      (source "illustrative default: any group with at least one person counts")
      (at-least (the people of g) 1)))
  (rule side-with-the-group
    (says "Choose what most people in the group chose, if the group counts as people like me.")
    (source "illustrative: written for batch 01; conformity to a reference group")
    (needs the-group)
    (answer (if (applies most-people-like-me the-group)
                (the option with the most (the share of option in the-group))
                no-answer))))


## The fact vocabulary (read at step 4; every field, one allowed value each)

[
 {
  "field": "stated-amount",
  "values": {
   "specific": "the persuadee names a concrete dollar or cent amount they will give right now",
   "zero": "the persuadee explicitly says they will give $0 or nothing",
   "unstated": "the persuadee never commits to a concrete number either way"
  }
 },
 {
  "field": "money-worry",
  "values": {
   "expressed": "the persuadee mentions being low on funds, needing the money for bills/family, or a tight budget",
   "absent": "no financial hardship or money concern is mentioned"
  }
 },
 {
  "field": "skepticism",
  "values": {
   "doubts-impact": "the persuadee questions whether the donation will really help, be used properly, or calls the ask unethical/manipulative",
   "trusts": "the persuadee expresses confidence that the charity is legitimate and effective",
   "neutral": "no opinion about the charity's trustworthiness or impact is expressed"
  }
 },
 {
  "field": "prior-giving",
  "values": {
   "regular-donor": "the persuadee states they already donate to charity/causes regularly, independent of this task",
   "non-donor": "the persuadee states they do not normally donate or have never donated",
   "unmentioned": "prior giving habits are not discussed"
  }
 },
 {
  "field": "refusal-language",
  "values": {
   "explicit-no": "the persuadee clearly says no, declines, or refuses to donate",
   "hedging": "the persuadee says maybe later, not right now, or is noncommittal without a flat refusal",
   "none": "no refusal or hedging language is present"
  }
 },
 {
  "field": "deferred-to-future",
  "values": {
   "yes": "the persuadee says they will research, consider, or donate at some future point instead of acting now",
   "no": "the persuadee does not push the decision to a later time"
  }
 },
 {
  "field": "enthusiasm",
  "values": {
   "high": "the persuadee reacts warmly, eagerly, or emotionally positively toward the cause and the ask",
   "low": "the persuadee is reluctant, annoyed, or resistant to the ask",
   "mixed": "the persuadee shows both sympathy and reluctance, or the tone is ambiguous"
  }
 }
]

## Output

For each conversation, one line of JSON, with the keys in this order:
{"id": "<conversation id>", "evidence": [...], "unknown": [...], "functions": [...], "interpretation": [...],
 "unassigned_facts": [...], "whatifs": [...], "program": "...", "notes": "..."}

Each conversation in your input file is one JSON line: {"id": ..., "conversation": "speaker: text\n..."}.
