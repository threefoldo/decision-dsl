(decision donation-7042
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Are you interested in donating to Save the Children today?") (evidence E2) (turn 5))
    (event (asks-about person charity-status) (words "Is it a charity organisation?") (evidence E5) (turn 6))
    (event (asks-about person helps-own-country) (words "Does it help children in USA?") (evidence E6) (turn 8))
    (event (asks-about person choice-of-recipient) (words "Do i choose which one to donate or not?") (evidence E7) (turn 10))
    (event (asks-about person asker-affiliation) (words "Are you part of that charity?") (evidence E8) (turn 12))
    (event (cites-rating persuader helping-children-abroad) (words "We are credentialed through the WHO and the United Nations in the great work that we do") (evidence E9) (turn 13))
    (event (asks-about person what-is-asked) (words "Great,you want me to donat money?") (evidence E10) (turn 14))
    (event (asks-for-some persuader helping-children-abroad) (words "I hope you would be willing to help us out today.") (evidence E11) (turn 15))
    (event (states-payment persuader 2) (words "You can choose any amount from $0 to all your payment ($2).") (evidence E3) (turn 17))
    (event (asks-about person asker-gift) (words "Will you also donate part of your hit?") (evidence E16) (turn 20)))
  (states
    (state (means-limited person money) (words "I would like to,but i need money)") (evidence E12) (turn 16) (hypothesis "the words may instead be read as (none-to-spare person money)") (alternative (none-to-spare person money))))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I would like to,but i need money)") (evidence E12) (turn 16)))
  (statements
    (choice donate-a-little (words "Cool,I will donate then around 30 cents") (evidence E14) (turn 18))
    (reason (for E14) (means-limited person money) (words "I would like to,but i need money)") (evidence E12) (turn 16))))
