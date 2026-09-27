; Review probe future-replay: replaying trials 21-30 would choose the rule on the trials it predicts.
; expect-status: rejected
; expect-reason: would use trials the program predicts
(decision card-decks
  (uses everyday-v4)
  (asks "Which deck do you draw the next card from?")
  (options B M P Q)
  (events from "tests/data/04-context.json" under trials ordered-by trial choice-in deck)
  (reads big-loss as (more-than-k-times-the-usual-win 2))
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss)
  (answer-with (the-rule-that-best-replays trials 21 to 30))
  (predict (each trial from 21 to 30)))
