You are modelling how one person reached a decision, in a small decision language. The setting: in an
online study, a "persuader" asks a "persuadee" to donate part of their task payment to the charity Save the
Children. Afterwards the persuadee either actually donates or gives nothing. You do not know which. Read the
conversation and describe this persuadee's decision.

The shared rule library (you may only use these rules; do not write new ones):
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


The facts you must record for the persuadee (every field, one allowed value each):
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

Write, in this order:
1. "account": 2-4 sentences in plain words: how you think this person reached their decision, citing their words.
2. "whatifs": exactly 3 what-ifs. Each changes ONE fact to another allowed value and states which choice your
   account says the person would then make: {"field": "...", "value": "...", "expect": "donate" or "give-nothing"}.
   Write these from your account, before writing the program.
3. "program": the DSL program, exactly in this form:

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

- QUOTE: the persuadee's exact words supporting the value, copied character for character from one of their turns.
  Use an empty quote "" only when the value records an absence (absent, mixed, neutral, no, none, unmentioned, unstated). Do not use the
  character " inside a quote; cut the quote short instead.
- (try ...): the library rules that apply to this person, ordered by what you think weighs most in THEIR decision,
  always ending with side-with-the-group. The first rule in the list that gives an answer decides.
- Copy the group clause exactly.

OUTPUT: for each conversation, one line of JSON: {"id": "<conversation id>", "account": "...", "whatifs": [...], "program": "..."}


Each conversation in your input file is one JSON line: {"id": ..., "conversation": "speaker: text\n..."}.
