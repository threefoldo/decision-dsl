(decision card-decks
  (uses everyday-v4)
  (asks "Which deck do you draw the next card from?")
  (options B Q X I)
  (events from "data/05-context.json" under trials ordered-by trial choice-in deck)
  (reads big-loss as (more-than-k-times-the-usual-win 2))
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss
       keep-to-the-same-deck
       try-the-least-tried-deck)
  (answer-with (the-rule-that-best-replays trials 11 to 20))
  (predict (each trial from 21 to 30)))
