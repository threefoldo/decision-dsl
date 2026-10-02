;; discovered-v1 · functional-v0.6 · concepts and rules accepted from the discovery engine (2026-10-02)
;; Each entry records its scores (explanatory gain, reuse, accuracy, complexity, redundancy) and the decisions that
;; motivated it. Programs use this layer; it extends the scenario.
(library discovered-v1
  (extends pfg-donation-v1)

  ;; accepted double-a-wanted-gift~without-serves-a-want: stage 3 (drop); gain 1, reuse 3, accuracy 0.75, complexity 3
  (rule double-a-wanted-gift~without-serves-a-want
    (says "double-a-wanted-gift, without the condition (serves-a-want ?o)")
    (source "discovery engine (accepted)")
    (elsewhere "a rule proposed by the discovery engine, to be stated for another domain on review")
    (when (would-be-matched ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
)
