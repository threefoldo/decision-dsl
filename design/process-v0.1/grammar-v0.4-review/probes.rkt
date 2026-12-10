#lang racket
;; Theoretical controls, not human evidence or an implementation of the proposed DSL.
(require json racket/runtime-path
         (file "../../../lib/representation/search-v0.4/search.rkt"))
(provide run-control controls)

;; Supply a complete library and decision body to the unchanged v0.4 runtime.
;; A temporary library is needed because v0.4 loads libraries by file path.
(define (run-control lib clauses)
  (define path (make-temporary-file "decisiondsl-review-~a.dsl"))
  (dynamic-wind
    (lambda () (call-with-output-file path #:exists 'truncate
                 (lambda (out) (write lib out))))
    (lambda ()
      (with-handlers ([exn:fail? (lambda (e) (hasheq 'status "rejected" 'reason (exn-message e)))])
        (run-forms (list `(decision review-control (uses ,(path->string path)) ,@clauses)))))
    (lambda () (delete-file path))))

(define flag-library
  '(library control
     (rule check-flag (says "Accept if eligible, otherwise decline.")
       (source "theoretical-control: explicitly supplied Boolean")
       (answer (if (the eligible of person) accept decline)))))
(define (flag-clauses fields)
  `((options accept decline) (person ,@fields)
    (try check-flag) (answer-with (first-rule-that-answers)) (predict once)))
(define lazy-library
  '(library control
     (rule safe (says "Return accept.") (source "theoretical-control") (answer accept))
     (rule crash (says "Invalid collection use; should not run when unselected.")
       (source "theoretical-control") (answer (total 1 for x in #t)))))
(define (lazy-clauses policy rules)
  `((options accept decline) (try ,@rules) (answer-with ,policy) (predict once)))
(define (binding-library condition)
  `(library control
     (rule check-binding (says "A false eligibility binding leads to decline.")
       (source "theoretical-control")
       (answer (with (eligible #f) (if ,condition accept decline))))))
(define binding-clauses
  '((options accept decline) (try check-binding)
    (answer-with (first-rule-that-answers)) (predict once)))
(define fallback-library
  '(library control
     (rule personal (says "Use personal eligibility.") (source "theoretical-control")
       (answer (if (the eligible of person) accept decline)))
     (rule fallback (says "Fallback accepts.") (source "theoretical-control") (answer accept))))

(define controls
  (list
   (list "known-true" flag-library (flag-clauses '((eligible #t))) "answers accept")
   (list "known-false" flag-library (flag-clauses '((eligible #f))) "answers decline")
   (list "absent-flag" flag-library (flag-clauses '()) "unknown")
   (list "correct-binding" (binding-library 'eligible) binding-clauses "answers decline")
   (list "misspelled-binding" (binding-library 'eligibile) binding-clauses "invalid scope/type under proposed design")
   (list "untried-bad-rule" lazy-library (lazy-clauses '(first-rule-that-answers) '(safe)) "answers accept")
   (list "unselected-bad-rule" lazy-library (lazy-clauses '(if #t safe crash) '(safe crash)) "static type rejection, or accept if deferred checking; never execute unselected branch")
   (list "later-bad-rule" lazy-library (lazy-clauses '(first-rule-that-answers) '(safe crash)) "diagnostic of eager policy evaluation")
   (list "unknown-then-fallback" fallback-library
         (lazy-clauses '(first-rule-that-answers) '(personal fallback))
         "v0.4 accepts by policy; proposed strict unknown semantics would block")))

(module+ main
  (write-json
   (for/list ([c controls])
     (match-define (list id lib clauses expected) c)
     (hasheq 'id id 'kind "theoretical-control" 'library (~s lib)
             'program_body (~s clauses) 'contract_or_comparison expected
             'actual (run-control lib clauses))))
  (newline))
