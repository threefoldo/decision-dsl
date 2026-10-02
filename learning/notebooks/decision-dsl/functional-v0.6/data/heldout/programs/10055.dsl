(decision donation-10055
  (uses discovered-v1)
  (events
    (event (has-given-to person helping-children) (words "I'll be honest with you, I have made donations to children's charities in the past.") (evidence E20) (turn 8))
    (event (life-event person witnessed-animal-abuse) (words "It's a very long story that begins with me witnessing a severe animal abuse (cats) case in my town.") (evidence E17) (turn 8))
    (event (points-to-need persuader helping-children-abroad) (words "In the first 2 months of 2018 alone 1000 children were reportedly killed or injured.") (evidence E23) (turn 9))
    (event (asks-about person helping-children-abroad) (words "Is that what this applies to?") (evidence E5) (turn 10))
    (event (points-to-need persuader helping-children-abroad) (words "syrian children have grown up facing daily threat of violence.") (evidence E24) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate from your task payment today?") (evidence E2) (turn 15))
    (event (claims-effective persuader donate-a-little) (words "Making a small donation today will indeed help children and their families in such sad situations.") (evidence E25) (turn 15))
    (event (asks-for-some persuader helping-children-abroad) (words "How much will you be donating today?") (evidence E3) (turn 17))
    (event (life-event person bought-car) (words "I live with my parents and I just bought a car last week which caused me an overdraft which I won't be caught up on until this coming Friday.") (evidence E19) (turn 18))
    (event (acknowledges-gift persuader person) (words "Thank you so much for your contribution.") (evidence E27) (turn 19)))
  (states
    (state (moved-by-need person helping-children-abroad) (words "It completely broke my heart because of their precious sweet innocence and intelligence.") (evidence E8) (turn 12))
    (state (moved-by-need person helping-children-abroad) (words "I wonder if each and every one is okay -- still alive.") (evidence E9) (turn 14))
    (state (none-to-spare person money) (words "I have no money right now which is why I'm on Mturk tonight.") (evidence E13) (turn 18))
    (state (committed-elsewhere person money) (words "I live with my parents and I just bought a car last week which caused me an overdraft which I won't be caught up on until this coming Friday.") (evidence E19) (turn 18) (because (life-event person bought-car)))
    (state (means-limited person money) (words "I'm very sorry I can't donate more tonight.") (evidence E14) (turn 20))
    (state (means-limited person money) (words "I would if I had at least $200 in my bank account.") (evidence E15) (turn 20)))
  (habits
    (habit (contributes-regularly person animal-rescue) (words "Like when I was in my twenties, but these days I have only made donations to animal rescue groups within the past two years.") (evidence E21) (turn 8) (because (life-event person witnessed-animal-abuse))))
  (actions
    (action (does person looks-up) (words "Yeah, I just looked it up. :)") (evidence E4) (turn 6)))
  (statements
    (choice (one-of donate-all donate-a-little) (words "Absolutely.") (evidence E10) (turn 16))
    (choice donate-all (words "Whatever my task payment will be.") (evidence E12) (turn 18))
    (reason (for E12) (none-to-spare person money) (words "I have no money right now which is why I'm on Mturk tonight.") (evidence E13) (turn 18))
    (reason (for E12) (committed-elsewhere person money) (words "I live with my parents and I just bought a car last week which caused me an overdraft which I won't be caught up on until this coming Friday.") (evidence E19) (turn 18))
    (reason (for E12) (means-limited person money) (words "I'm very sorry I can't donate more tonight.") (evidence E14) (turn 20))
    (reason (for E12) (means-limited person money) (words "I would if I had at least $200 in my bank account.") (evidence E15) (turn 20))
    (judgment (approves person helping-children-abroad) (words "I like that it's non-governmental.") (evidence E6) (turn 6))))
