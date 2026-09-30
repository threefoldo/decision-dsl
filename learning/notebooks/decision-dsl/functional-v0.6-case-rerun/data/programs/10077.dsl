(decision donation-10077
  (uses pfg-donation-v5)
  (events
    (event (asks-for-some persuader charity) (words "would you donate") (evidence E3) (turn 3))
    (event (asks-about person charity) (words "to what charity?") (evidence E4) (turn 4))
    (event (asks-for-some persuader helping-children) (words "im saying for children") (evidence E5) (turn 5))
    (event (names-amount person amount-25-a-month) (words "About 25 a month") (evidence E7) (turn 6))
    (event (names-amount persuader amount-5-usd) (words "me too even its 5 dollar") (evidence E8) (turn 7))
    (event (asks-about person cause-of-gift) (words "Do you think it's about children needing food or about disabilities in children?") (evidence E9) (turn 8))
    (event (asks-about person persuader-gift) (words "Yes, they ask for 50 dollars a month, would you ever give that much?") (evidence E11) (turn 14))
    (event (names-amount persuader amount-5-usd) (words "i would do 5") (evidence E14) (turn 19))
    (event (names-amount person amount-25) (words "I will donate 25") (evidence E15) (turn 20)))
  (preferences
    (preference (interested-in person helping-children) (words "ok, yes I probably would.") (evidence E6) (turn 6))
    (preference (moved-by-need person helping-children) (words "Yes they do, many children with many different types of disabilities.") (evidence E12) (turn 16) (hypothesis "the need named is that of Shriners Hospital's patients, another charity, not the need behind this gift"))
    (preference (interested-in person helping-children) (words "So, we're in agreement, we would both contribute to this charity?") (evidence E13) (turn 18))))
