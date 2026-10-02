;; discovered-v1 · functional-v0.6 · concepts and rules accepted from the discovery engine (2026-10-02)
;; Each entry records its scores (explanatory gain, reuse, accuracy, complexity, redundancy) and the decisions that
;; motivated it. Programs use this layer; it extends the scenario.
(library discovered-v1
  (extends pfg-donation-v1)

  ;; accepted serve-a-wanted-goal~via-c-cf832b: stage 4 (concept); gain 1, reuse 3, accuracy 0.75, complexity 8
  (define-concept c-cf832b (?o) (level 2) (says "discovered: (and (option ?o) (serves ?o ?g) (kind-of ?g ?k) (asks-about person ?k) (does person ?x2))") (source "discovery engine")
    (option ?o) (serves ?o ?g) (kind-of ?g ?k) (asks-about person ?k) (does person ?x2))
  (rule serve-a-wanted-goal~via-c-cf832b
    (says "serve-a-wanted-goal, with the concept c-cf832b in place of (serves-a-want ?o)")
    (source "discovery engine (accepted)")
    (elsewhere "a rule proposed by the discovery engine, to be stated for another domain on review")
    (when (c-cf832b ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
)
