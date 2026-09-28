(decision donation
  (uses everyday-v5)
  (asks "After the conversation, did the persuadee donate as they said, or give nothing?")
  (options donate-as-said give-nothing)
  (person (commitment firm) (commitment-words "OK perfect!  Let's both do .15 but split among Ronald McDonald and Save the Children!")
          (amount-revised no) (revision-words ""))
  (group "persuadees who stated an intention (the disclosed baseline)" (people 198)
    (share donate-as-said 0.57) (share give-nothing 0.43))
  (try a-hedged-or-revised-promise-is-not-kept
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
