;; discovered-v1 · functional-v0.6 · concepts and rules accepted from the discovery engine (2026-10-02)
;; Each entry records its scores (explanatory gain, reuse, accuracy, complexity, redundancy) and the decisions that
;; motivated it. Programs use this layer; it extends the scenario.
(library discovered-v1
  (extends pfg-donation-v1)

  ;; accepted not-without-what-they-require~via-moved-by-need: stage 3 (alternative); gain 1, reuse 6, accuracy 0.5, complexity 4
  (rule not-without-what-they-require~via-moved-by-need
    (says "not-without-what-they-require, with (moved-by-need person ?q) in place of (requires person ?q)")
    (source "discovery engine (accepted)")
    (elsewhere "a rule proposed by the discovery engine, to be stated for another domain on review")
    (when (moved-by-need person ?q) (option ?o) (serves ?o ?g) (no (has-property ?g ?q)))
    (then (add (will-not-take ?o))))
)
