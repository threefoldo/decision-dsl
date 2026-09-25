#lang racket
(require json)

;; The notebook sends file locations and optional circumstance edits, never a target answer.
(define request (read-json))
(define support
  (build-path (hash-ref request 'root) "lib/representation/r01-process-trace.rkt"))
(define-values (person facts) ((dynamic-require support 'load-person-inputs) request))
(define make-process-trace (dynamic-require support 'make-process-trace))
(define attributes (hash-ref person 'attributes))
(define persona-label
  (format "~a year old ~a respondent"
          (hash-ref (hash-ref attributes 'age) 'display_value)
          (hash-ref (hash-ref attributes 'sex) 'display_value)))

;; Frozen choice-r10 forms: inputs, units, predicates, and survey option identifiers.
;; The English meanings of the satisfaction options are in the questionnaire.
;; '?' preserves the grammar's missing semantic content for these option bodies.
(define program
  `(decision satfin-p0001
     (subject "household financial satisfaction")
     (entity respondent person ,persona-label)
     (dimension coverage month "months of essential spending")
     (define bills-paid ,(hash-ref facts 'essential_bills_paid))
     (define reserve (quantity ,(hash-ref facts 'reserve_months) month))
     (define interruption (quantity ,(hash-ref facts 'interruption_months) month))
     (define reserve-covers (>= (ref reserve) (ref interruption)))
     (alternatives closed
       (option pretty-well ?)
       (option more-or-less ?)
       (option not-satisfied ?))))

;; Native Racket control is the proposed personal policy; no new DSL keywords.
;; check! returns AND records the actual r10 evaluation. choose! records selection and stops.
(define-values (check! choose!) (make-process-trace program person facts))
(define answer-and-trace
  (let ([paid (check! "R1" 'bills-paid)])
    (cond
      [(eq? paid '?) (choose! "R1-missing" 'unresolved)]
      [(eq? paid #f) (choose! "R1" 'not-satisfied)]
      [else
       (let ([covers (check! "R2" 'reserve-covers)])
         (cond
           [(eq? covers '?) (choose! "R2-missing" 'unresolved)]
           [(eq? covers #t) (choose! "R2" 'pretty-well)]
           [else (choose! "R3" 'more-or-less)]))])))
(write-json answer-and-trace)
(newline)
