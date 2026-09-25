#lang racket
;; Data loading and instrumentation only. Selection rules live in the visible program.
(require json "decision-choice-r10-candidate/core.rkt")
(provide load-person-inputs make-process-trace)

(define (load-person-inputs request)
  (define root (hash-ref request 'root))
  (define (load relative)
    (call-with-input-file (build-path root relative) read-json))
  ;; This corpus packet contains background and missingness, not the target answer.
  (define person
    (hash-ref (load "corpus/R01/round-01/cases/P0001.json") 'recorded_background))
  (define generated
    (load "learning/notebooks/decision-dsl/data/P0001-generated.json"))
  (define overrides (hash-ref request 'overrides (hash)))
  (define fields '(essential_bills_paid reserve_months interruption_months))
  (for ([key (in-hash-keys overrides)])
    (unless (memq key fields) (error 'inputs "not an editable circumstance: ~a" key)))
  (define facts
    (for/hash ([key fields])
      (define raw (hash-ref overrides key (lambda () (hash-ref generated key 'null))))
      (define value (if (eq? raw 'null) '? raw))
      (unless (or (eq? value '?)
                  (if (eq? key 'essential_bills_paid)
                      (boolean? value)
                      (and (real? value) (rational? value) (>= value 0))))
        (error 'inputs "invalid value for ~a: ~s" key raw))
      (values key value)))
  (values person facts))

(define (make-process-trace program person facts)
  (parse-decision program)
  (define events '())
  (define stopped? #f)
  (define options
    (for/first ([clause (cddr program)] #:when (eq? (car clause) 'alternatives))
      (map cadr (cddr clause))))
  (define (record! event)
    (when stopped? (error 'trace "cannot execute a step after selection has stopped"))
    (set! events (cons event events)))
  (define (check! rule term)
    (define value (evaluate-expression program `(ref ,term)))
    (record! (hash 'rule rule 'operation "evaluate" 'term (symbol->string term)
                   'expression (format "~s" (term-of program term))
                   'value (if (eq? value '?) "unknown" value)))
    value)
  (define (choose! rule answer)
    (unless (or (eq? answer 'unresolved) (memq answer options))
      (error 'trace "answer is not a declared survey option: ~s" answer))
    (record! (hash 'rule rule 'operation "select-and-stop"
                   'answer (symbol->string answer)))
    (set! stopped? #t)
    (hash 'person_id (hash-ref person 'id)
          'grammar grammar-version
          'inputs (for/hash ([(k v) (in-hash facts)])
                    (values k (if (eq? v '?) 'null v)))
          'answer (symbol->string answer)
          'trace (reverse events)))
  (values check! choose!))
