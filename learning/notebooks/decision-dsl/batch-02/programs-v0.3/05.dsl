(decision card-decks
  (uses everyday-v3)
  (asks "Which deck do you draw the next card from?")
  (options B Q X I)
  (events from "data/05-context.json" under trials ordered-by trial choice-in deck)
  (reads (big-loss t) as (more-than (the lost of t) (times 2 (usual-win (the deck of t)))))
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss
       keep-to-the-same-deck
       try-the-least-tried-deck)
  (answer-with (the-rule-that-best-replays trials 11 to 20))
  (predict (each trial from 21 to 30)))
