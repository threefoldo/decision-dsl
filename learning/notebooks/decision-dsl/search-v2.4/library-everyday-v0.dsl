; Illustrative rule library for the Foundation v2.4 teaching notebooks.
; Proposed notation, not DSL v0.2. Entries are everyday decision rules written for these examples;
; they are not yet extracted from the three books with source locations.
(library everyday-v0

  ; Meanings of vague words. Each can be read against several reference facts; the search tries
  ; this person's fact first, then the group's, then the population's.
  (meaning cheap (attr price) (op <=)
    (refs person.budget group.typical-price population.typical-price)
    (source "everyday usage: cheap compared with a reference price"))
  (meaning not-too-much (attr price) (op <=)
    (refs person.last-phone-price group.typical-price population.typical-price)
    (source "everyday usage: too much compared with what one usually pays"))
  (meaning not-a-large-pay-cut (attr pay-cut) (op <=)
    (refs person.affordable-cut group.typical-accepted-cut population.typical-accepted-cut)
    (source "everyday usage: a pay cut is large when it exceeds what can be absorbed"))

  ; Requirements: remove options that fail.
  (rule seat-everyone (kind require) (when person.household-size)
    (test seats >= person.household-size)
    (source "common sense: a family car seats the household"))

  ; Preferences: rank the options that remain, in the order listed here.
  (rule stated-reason-first (kind prefer) (when reason-for)
    (liked-first)
    (source "a stated reason for an option counts in its favor"))
  (rule stated-priority-first (kind prefer) (when person.priority)
    (higher-on person.priority) (scale low medium high)
    (source "an option better on a stated priority ranks higher"))
  (rule daily-commute-running-cost (kind prefer) (when (person.commute = daily))
    (order running-cost low medium high)
    (source "common sense: daily driving makes running cost matter"))

  ; Weighing rules: used only when a soft limit ("don't want to…") would remove an option the
  ; person gave a reason for. Both directions exist; the search tries each.
  (rule liking-outweighs-soft-limit (kind weigh)
    (source "compensatory choice: a strong reason can outweigh a soft limit"))
  (rule limit-outweighs-liking (kind weigh)
    (source "noncompensatory choice: a limit removes an option whatever its merits")))
