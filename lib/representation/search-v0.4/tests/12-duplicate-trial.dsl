; Two events with the same trial number cannot be ordered: rejected.
; expect-status: rejected
; expect-reason: two events share the same trial
(decision card-decks
  (uses everyday-v4)
  (asks "Which deck do you draw the next card from?")
  (options B M P Q)
  (events from "tests/data/04-duplicate-trial.json" under trials ordered-by trial choice-in deck)
  (reads big-loss as (more-than-k-times-the-usual-win 2))
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss)
  (answer-with (the-rule-that-best-replays trials 11 to 20))
  (predict (each trial from 21 to 30)))
