(decision card-decks
  (uses everyday-v1)
  (asks "Which deck do you draw the next card from?")
  (choose-from U E G M)
  (sample "05")
  (reads (big-loss t) as (more-than (the lost of t) (times 2 (usual-win (the deck of t)))))
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss)
  (answer-with (the-rule-that-best-replays trials 11 to 20))
  (predict trials 21 to 30))
