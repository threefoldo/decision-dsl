#lang racket
(require rackunit racket/runtime-path "core.rkt"
         (prefix-in previous: (file "../concepts-v0.1/core.rkt")))
(define-runtime-path examples "../../../learning/notebooks/decision-dsl")
(define (specimen name [version "concepts-v0.2"])
  (call-with-input-file (build-path examples version (string-append name ".concept")) read-model))
(define (run form) (json-value (run-model form)))
(define (query data id)
  (hash-ref (findf (lambda (q) (equal? (hash-ref q 'id) id)) (hash-ref data 'queries)) 'result))
(define (value data id) (hash-ref (query data id) 'value))
(define (status data id) (hash-ref (value data id) 'status))
(define (extra name . forms) (run (append (specimen name) forms)))

(test-case "v0.2 migration preserves the original four sample assessments and expectations"
  (for ([name '("color" "fruit" "composition" "birds")]
        [checks '(("west-red" "east-red" "missing-red" "arc-red" "measured-red")
                  ("attributed-apple" "geometric-apple" "recipe-class" "sweetness-expectation")
                  ("green-member" "specialization" "failed-conjunction" "purple-repaired" "changed-class" "disjunctive-member" "hull-error")
                  ("bird-default" "penguin-default" "remains-bird" "remains-animal" "geometric-membership"
                   "observation-defeats-default" "observed-still-bird" "conflicting-evidence"))])
    (define old (previous:json-value (previous:run-model (specimen name "concepts-v0.1"))))
    (define new (run (specimen name)))
    (for ([id checks])
      (check-equal? (hash-ref (query new id) 'status) "ok")
      (check-equal? (status new id) (hash-ref (query old id) 'status) (format "~a / ~a" name id)))))

(test-case "metric accounts preserve numerical comparisons and dispatch licensed quality gaps"
  (for ([name '("color" "fruit")]
        [checks '(("separation") ("tomato-appearance" "date-appearance" "tomato-dessert" "date-dessert" "atypical-distance"))])
    (define old (previous:json-value (previous:run-model (specimen name "concepts-v0.1"))))
    (define new (run (specimen name)))
    (for ([id checks])
      (check-= (hash-ref (value new id) 'distance) (hash-ref (query old id) 'distance) 1e-12)
      (define steps (hash-ref (query new id) 'trace))
      (check-equal? (hash-ref (first steps) 'operation) "distance")
      (check-true (andmap (lambda (s) (equal? (hash-ref s 'operation) "gap")) (rest steps)))))
  (define r (run (specimen "fruit")))
  (check-true (< (hash-ref (value r "tomato-appearance") 'distance) (hash-ref (value r "date-appearance") 'distance)))
  (check-true (> (hash-ref (value r "tomato-dessert") 'distance) (hash-ref (value r "date-dessert") 'distance))))

(test-case "exact region laws retain nonconvex union and empty refinement"
  (define r (extra "composition"
    '(query idempotent (call intersect green-banana green-banana))
    '(query subset-union (call subset green either-color))
    '(query projected-superset (call subset banana-template shape-and-taste))
    '(query projection-idempotent (call project shape-and-taste (labels shape taste)))
    '(query empty-refinement (call refine purple-and-template purple-sample (text "control evidence")))
    '(query empty-again (call refine purple-and-template
       (call refine purple-and-template purple-sample (text "control evidence")) (text "repeated evidence")))))
  (check-equal? (hash-ref (value r "intersection-region") 'value) (hash-ref (value r "idempotent") 'value))
  (check-equal? (status r "subset-union") "subset")
  (check-equal? (status r "projected-superset") "subset")
  (check-equal? (hash-ref (value r "projected-region") 'value) (hash-ref (value r "projection-idempotent") 'value))
  (check-equal? (status r "hull-error") "excluded")
  (check-equal? (hash-ref (hash-ref (value r "empty-refinement") 'value) 'boxes) '())
  (check-equal? (hash-ref (hash-ref (value r "empty-again") 'value) 'boxes) '())
  (define provenance (hash-ref (value r "projected-region") 'provenance))
  (check-equal? (hash-ref (last provenance) 'lost-domains) '("color")))

(test-case "hue zero and period aliases behave identically at region boundaries"
  (define r (extra "color"
    '(property seam color (in surfaces) (box (hue (one 0))))
    '(bind at-zero (description surfaces (about "seam" "t0" "control") (claims)
       (values (hue (one 0)) (saturation (one 0.7)) (brightness (one 0.5)))))
    '(bind at-period (description surfaces (about "same hue" "t0" "control") (claims)
       (values (hue (one 360)) (saturation (one 0.7)) (brightness (one 0.5)))))
    '(query zero-in (call assess seam at-zero))
    '(query period-in (call assess seam at-period))
    '(query alias-distance (call distance balanced at-zero at-period))
    '(query singleton-subset (call subset seam red))))
  (check-equal? (status r "zero-in") "included")
  (check-equal? (status r "period-in") "included")
  (check-= (hash-ref (value r "alias-distance") 'distance) 0 1e-12)
  ;; Hue alone does not imply the saturation and brightness restrictions in red.
  (check-equal? (status r "singleton-subset") "not-subset"))

(test-case "classification, defaults and observation refinement retain their distinct meanings"
  (define r (extra "birds"
    '(query original initial) '(query observed-data observed) '(query identified-data identified)
    '(concept gliding-kind (in animals) (boundary ?) (parents bird) (typical (flying yes)) (basis "Authored incomparable subtype"))
    '(query incomparable (call expect (call identify identified gliding-kind (text "second attributed subtype")) flying))))
  (check-equal? (hash-ref (value r "bird-default") 'expected) "yes")
  (check-equal? (hash-ref (value r "penguin-default") 'expected) "no")
  (check-equal? (hash-ref (value r "penguin-default") 'specific-defaults) '(("penguin" "no")))
  (check-equal? (hash-ref (value r "observation-defeats-default") 'observed) "no")
  (check-equal? (status r "incomparable") "unresolved")
  (define original (hash-ref (value r "original") 'value))
  (define observed (hash-ref (value r "observed-data") 'value))
  (define identified (hash-ref (value r "identified-data") 'value))
  (check-equal? (hash-ref original 'about) (hash-ref observed 'about))
  (check-equal? (hash-ref original 'claims) (hash-ref observed 'claims))
  (check-equal? (hash-ref original 'boxes) (hash-ref identified 'boxes))
  (check-equal? (hash-ref (first (hash-ref original 'boxes)) 'flight-capability) '("yes" "no")))

(test-case "new accounts reject missing measurement structure, space mixing and erased applicability"
  (define ordered (specimen "composition"))
  (check-exn #rx"supplies no measured gap"
    (lambda () (run (append ordered
      '((geometry invalid (in fruits) (within euclidean) (across additive)
          (domain-weights (color 1) (taste 1) (shape 1))
          (dimension-weights (hue 180 1/3) (saturation 1 1/3) (brightness 1 1/3) (sweetness 1 1) (roundness 1 1))
          (warrant "Numbers alone are insufficient")))))))
  (check-exn #rx"cannot ignore joint applicability"
    (lambda () (run (append (specimen "hue") '((space invalid (domains color) (regions finite-boxes)))))))
  (define r (extra "color"
    '(space other-surfaces (domains color) (regions finite-boxes))
    '(property other-red color (in other-surfaces) (box (hue (arc 345 15))))
    '(query mismatched (call intersect red other-red))
    '(query partial-distance (call distance balanced west missing))
    '(query gap-is-not-coordinate (call compare
       (call gap (value saturation 0.8) (value saturation 0.7)) (value saturation 0.3)))
    '(query boundary-missing (call intersect red-surface (value hue 1)))))
  (check-equal? (hash-ref (query r "mismatched") 'status) "invalid")
  (check-equal? (hash-ref (query r "partial-distance") 'status) "unknown")
  (check-equal? (hash-ref (query r "gap-is-not-coordinate") 'status) "invalid")
  (check-equal? (hash-ref (query r "boundary-missing") 'status) "invalid"))
