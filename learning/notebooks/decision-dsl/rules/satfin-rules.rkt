#lang racket
(provide decide-satfin trace-satfin)
(define (trace-satfin facts)
  (define paid (hash-ref facts 'essential_bills_paid))
  (define interruption (hash-ref facts 'interruption_months))
  (define reserve (hash-ref facts 'reserve_months))
  (cond
    [(not paid) (list (list 'essential-bills-paid paid) (list 'answer 'not-satisfied))]
    [(>= reserve interruption)
     (list (list 'essential-bills-paid paid) (list 'reserve-months reserve)
           (list 'interruption-months interruption) (list 'comparison 'covers)
           (list 'answer 'pretty-well))]
    [else
     (list (list 'essential-bills-paid paid) (list 'reserve-months reserve)
           (list 'interruption-months interruption) (list 'comparison 'does-not-cover)
           (list 'answer 'more-or-less))]))
(define (decide-satfin facts)
  (last (first (filter (lambda (x) (and (pair? x) (eq? (first x) 'answer))) (trace-satfin facts)))))
