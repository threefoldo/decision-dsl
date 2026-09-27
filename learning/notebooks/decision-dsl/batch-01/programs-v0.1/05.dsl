(decision card-decks
  (uses everyday-v1)
  (asks "Which deck do you draw the next card from?")
  (options U E G M)
  (events from "data/05-context.json" under trials ordered-by trial choice-in deck)
  (reads (big-loss t) as (more-than (the lost of t) (times 2 (usual-win (the deck of t)))))
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss)
  (answer-with (the-rule-that-best-replays trials 11 to 20))
  (predict (each trial from 21 to 30)))
