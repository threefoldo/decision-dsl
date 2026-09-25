#lang racket
(require rackunit json racket/runtime-path "core.rkt"
         (prefix-in previous: (file "../concepts-v0.2/core.rkt")))
(define-runtime-path root "../../..")
(define (specimen folder name)
  (call-with-input-file (build-path root "corpus/decision-v0.2" folder (string-append name ".dsl")) read-model))
(define (run m) (json-value (run-model m)))
(define (result r id) (hash-ref (findf (lambda(q)(equal? (hash-ref q 'id) id)) (hash-ref r 'queries)) 'result))
(define (value r id) (hash-ref (result r id) 'value))
(define (change x before after)
  (cond [(equal? x before) after] [(list? x) (map (lambda(v)(change v before after)) x)] [else x]))
(define (fails? m) (check-exn exn:fail? (lambda () (run m))))
(define satfin (specimen "controls" "satfin-hypothesis"))
(define uncertainty (specimen "controls" "typed-uncertainty"))
(define action (specimen "controls" "action-scope"))

(test-case "all nine previous concept specimens retain every result and full operation trace"
  (define path (build-path root "learning/notebooks/decision-dsl/concepts-v0.2"))
  (for ([p (in-directory path)] #:when (regexp-match? #rx"[.]concept$" (path->string p)))
    (define old (call-with-input-file p read-model))
    (define current `(decision-model ,(second old) (version "decision-v0.2") ,@(cdddr old)))
    (check-equal? (hash-ref (run current) 'queries)
                  (hash-ref (previous:json-value (previous:run-model old)) 'queries)
                  (path->string p))))

(test-case "ordered policy reproduces authored hypothesis and never asserts adoption or occurrence"
  (define r (run satfin))
  (check-equal? (hash-ref (value r "computed-answer") 'option) "middle")
  (check-equal? (hash-ref (value r "computed-answer") 'adopted) #f)
  (check-equal? (value r "actual-selections") '())
  (check-equal? (value r "occurrences") '())
  (check-equal? (hash-ref (hash-ref (value r "computed-answer") 'policy) 'status) "hypothesis")
  (check-equal? (map (lambda(s)(hash-ref s 'operation)) (hash-ref (result r "computed-answer") 'trace))
                '("resolve" "view" "equal" "view" "specialize" "view" "assess")))

(test-case "discriminating input substitutions alter policy only through explicit guards"
  (for ([before (list '(reserves 2 month) '(settlement paid))]
        [after (list '(reserves 4 month) '(settlement unpaid))]
        [chosen '("high" "low")])
    (check-equal? (hash-ref (value (run (change satfin before after)) "computed-answer") 'option) chosen))
  (define no-pay (run (change satfin '(settlement paid) '(settlement unpaid))))
  (check-equal? (length (hash-ref (value no-pay "computed-answer") 'checks)) 1)
  (define equivalent (run (change satfin '(reserves 2 month) '(reserves 1/6 year))))
  (check-equal? (hash-ref (value equivalent "computed-answer") 'option) "middle"))

(test-case "unknown, interval overlap, and inconsistency cannot fall through to a definite answer"
  (for ([before (list '(settlement paid) '(reserves 2 month) '(reserves 2 month) '(reserves 2 month))]
        [after (list '(settlement ?) '(reserves ? month) '(reserves (interval 3 5) month) '(reserves empty month))])
    (define resolution (value (run (change satfin before after)) "computed-answer"))
    (check-equal? (hash-ref resolution 'status) "unresolved")
    (check-false (hash-ref resolution 'option))))

(test-case "malformed and unsupported policies are not mistaken for false guards"
  (fails? (change satfin '(choose low) '(choose absent)))
  (fails? (change satfin '(test (call assess adequate available) included)
                         '(test (call assess adequate available) #t)))
  (fails? (change satfin '(test (call assess adequate available) included) '(test available included)))
  (define unsupported (run (change satfin '(call equal paid (value settlement unpaid))
                                          '(call ratio paid (value settlement unpaid)))))
  (check-equal? (hash-ref (result unsupported "computed-answer") 'status) "unsupported"))

(test-case "policy identity names carry no operation or option meaning"
  (define ids '(financial-answer household respondent reserves interruption reserve-domain interruption-domain
                                coverage available benchmark adequate high middle low))
  (define renamed
    (for/fold ([m satfin]) ([id ids] [n (in-naturals)]) (change m id (string->symbol (format "N~a" n)))))
  (define r (value (run renamed) "computed-answer"))
  (check-equal? (hash-ref r 'option) (format "N~a" (index-of ids 'middle)))
  (check-equal? (hash-ref (second (second (third (hash-ref r 'meaning)))) 'value) "more-or-less")
  (check-equal? (map (lambda(c)(hash-ref c 'judgment)) (hash-ref r 'checks)) '(#f "excluded")))

(test-case "actions retain participant roles and scope; changing commands to requests changes retrieval"
  (define r (run action))
  (define command (first (value r "directed-action")))
  (check-equal? (second command) '("entity" "host" "person" "host"))
  (check-equal? (third command) '("entity" "traveller" "person" "visitor"))
  (check-equal? (first (fourth command)) "visit")
  (check-equal? (value r "reported-events") '())
  (check-equal? (value (run (change action '(commands (ref host) (ref traveller) (ref trip))
                                         '(requests (ref host) (ref traveller) (ref trip)))) "directed-action") '())
  (fails? (change action '(commands (ref host) (ref traveller) (ref trip))
                         '(commands (ref traveller) (ref host) (ref trip)))))

(test-case "measurement, uncertainty, arithmetic and probability share interpreted quality identity"
  (define r (run uncertainty))
  (check-equal? (hash-ref (value r "surplus") 'role) "difference")
  (check-equal? (hash-ref (value r "temperature-difference") 'value) 18)
  (check-equal? (value r "probability-six-months") 0.75)
  (check-equal? (value r "probability-unlisted") "not-in-support")
  (check-equal? (value (run (append uncertainty '((query unknown-probability
     (call probability uncertainty-example (label chances) (value reserve ? month)))))) "unknown-probability") "?")
  (fails? (change uncertainty '(datum four-months) '(value temperature 4 C)))
  (fails? (change uncertainty '(quality reserve) '(quality temperature)))
  (fails? (change uncertainty '(mass (datum half-year) 3/4) '(mass (datum half-year) 1/4))))

(test-case "bare quantities and numeric arithmetic on ordered labels are rejected"
  (fails? (change uncertainty '(datum four-months) '(quantity 4 month)))
  (fails? (change uncertainty '(difference (datum half-year) (datum four-months))
                   '(difference (difference reserve 6 month) (difference reserve 4 month))))
  (define r (run (specimen "controls" "ordinal-choice")))
  (check-equal? (hash-ref (result r "no-ratio") 'status) "unsupported"))

(test-case "source coding and missingness are retained without arithmetic on brackets"
  (define sample (specimen "survey" "P0001"))
  (define r (run sample))
  (check-equal? (hash-ref (value r "income-category") 'value) (hash 'code 20 'label "$60,000 to $74,999"))
  (check-equal? (value r "income-order") "equal")
  (check-equal? (hash-ref (result r "income-ratio") 'status) "unsupported")
  (check-equal? (hash-ref (value r "resolution") 'status) "unresolved")
  (fails? (change sample '(recorded 20 "$60,000 to $74,999") '(recorded 20 "$20,000 to $22,499")))
  (define cross (run (append sample '((query cross-quality
    (call compare (call view profile (label income16)) (call view profile (label educ))))))))
  (check-equal? (hash-ref (result cross "cross-quality") 'status) "invalid"))

(test-case "Boolean composition preserves unknown without defeating decisive known falsity"
  (define added
    (change uncertainty '(define enough (>= (datum half-year) (datum four-months)))
      '(define enough (and #f (>= (value reserve ? month) (datum four-months))))))
  (check-equal? (value (run added) "enough") #f))

(test-case "reported measurements license arithmetic through explicit decoding; top-coded categories do not"
  (define sample (append (specimen "survey" "P0001")
    '((query age-gap (call difference (call view profile (label age)) (category age 30)))
      (query top-coded-ratio (call ratio (call view profile (label babies)) (call view profile (label babies)))))))
  (define r (run sample))
  (check-equal? (hash-ref (value r "age-gap") 'value) 38)
  (check-equal? (hash-ref (value r "age-gap") 'unit) "year")
  (check-equal? (hash-ref (result r "top-coded-ratio") 'status) "unsupported")
  (define recoded (change (change sample '(68 "68" (value 68 year)) '(68000 "68" (value 68 year)))
                          '(recorded 68 "68") '(recorded 68000 "68")))
  (check-equal? (hash-ref (value (run recoded) "age-gap") 'value) 38))

(test-case "complete closed support rejects duplicated states under unit conversion"
  (fails? (change uncertainty '(possibilities closed (datum four-months) (datum half-year))
                             '(possibilities closed (datum half-year) (value reserve 6 month)))))

(test-case "reader and binder reject extra programs, duplicate declarations, cycles and malformed unused content"
  (check-exn exn:fail? (lambda () (read-model (open-input-string "(a) (b)"))))
  (fails? (append satfin '((bind paid (value settlement paid)))))
  (fails? (change action '(define trip (visit (ref traveller) (ref host) (ref home))) '(define trip (ref trip))))
  (fails? (change action '(define permit (permission (ref host) (ref traveller) (ref trip) granted))
                         '(define permit (not-declared (ref host))))))
