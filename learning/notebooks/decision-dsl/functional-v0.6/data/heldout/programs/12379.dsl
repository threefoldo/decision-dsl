(decision donation-12379
  (uses discovered-v1)
  (events
    (event (asks-about person task) (words "What are we working on here ?") (evidence E4) (turn 4))
    (event (asks-for-some persuader helping-children-abroad) (words "I am asking you on the behalf of save the children charity to donate for the noble cause.") (evidence E1) (turn 5))
    (event (asks-about person recipient) (words "Where is the  charity  located ? where do they serve?") (evidence E5) (turn 6))
    (event (asks-about person payment-method) (words "Can we donate by  Paypal or how do we donate ?") (evidence E6) (turn 8))
    (event (answers persuader person payment-method) (words "Your donation will be directly deducted from your task payment.") (evidence E2) (turn 9))
    (event (asks-about person others-giving) (words "Are many people donating ?") (evidence E7) (turn 10))
    (event (appeals-to persuader moral-duty) (words "We beleive that we people are the part of solution and every one of us has the moral responsibility to help.") (evidence E8) (turn 11))
    (event (asks-about person gift-target) (words "Can I ask that my donation goes to a specific cause or country ?") (evidence E10) (turn 12))
    (event (asks-about person how-to-give) (words "How do I go about  donating ?") (evidence E12) (turn 14))
    (event (treats-as-decided persuader person) (words "Thank you. You have made a great decision.") (evidence E13) (turn 15))
    (event (answers persuader person how-to-give) (words "You can select any amount you like from your task money.") (evidence E14) (turn 15))
    (event (asks-about person recipient) (words "Is there a link that you can give so I can get a little  more information ?") (evidence E15) (turn 16)))
  (states
    (state (feels-duty person helping-children) (words "I  have to agree with you.") (evidence E9) (turn 12) (hypothesis "'I have to agree with you' accepts the persuader's claim that everyone has a moral responsibility to help; other reading: politeness before the next question, no duty accepted")))
  (preferences
    (preference (pays-by person website) (words "ok  time for me to donate  .. send me there , Thanks") (evidence E17) (turn 20) (hypothesis "'send me there' asks to give through the website linked at turn 17; other reading: asks to go on to the task's own donation step; the manager takes the gift as a task gift")))
  (actions
    (action (does person looks-up) (words "Oh  wow you do a lot of different things ! You should be proud!") (evidence E16) (turn 18) (hypothesis "'you do a lot of different things' follows the link of turn 17 and implies the site was read")))
  (statements
    (choice (one-of donate-all donate-a-little) (words "ok  time for me to donate  .. send me there , Thanks") (evidence E17) (turn 20))
    (judgment (approves person helping-children-abroad) (words "Ok That  sounds  great !") (evidence E11) (turn 14))
    (judgment (approves person helping-children-abroad) (words "Oh  wow you do a lot of different things ! You should be proud!") (evidence E16) (turn 18))))
