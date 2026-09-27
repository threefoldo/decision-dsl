(decision card-decks
  (asks "Which deck do you draw the next card from?")
  (choose-from U E G M)
  (sample "05")
  (reads big-loss as more-than-twice-the-usual-win)
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss)
  (answer-with the rule that best replays trials 11 to 20)
  (predict trials 21 to 30))
