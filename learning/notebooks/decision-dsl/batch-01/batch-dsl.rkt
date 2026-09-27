#lang racket/base
;; Runs one DSL program from verification batch 01 and prints what it concludes, as JSON.
;;
;; A program is (decision KIND clause ...). The runner never receives the outcome: it reports, for every rule the
;; program tries, the answer that rule gives and why; and the answer the program's own policy picks.
;; Every keyword and rule name is checked. An unknown one rejects the whole program instead of being ignored.
;;
;; Usage: racket batch-dsl.rkt < program.dsl

(require json racket/list racket/string racket/format racket/runtime-path racket/math)
(define-runtime-path here ".")

;; ------------------------------------------------------------------ strict reading

(define (fail fmt . args) (raise-user-error 'program (apply format fmt args)))

(define ALLOWED
  (hash 'odd-one-out '(asks choose-from knows group trial try answer-with)
        'card-decks '(asks choose-from sample reads try answer-with predict)
        'presidential-vote '(asks choose-from knows group reads try answer-with)
        'financial-satisfaction '(asks choose-from knows population group try answer-with)
        'self-description '(asks scale knows related check group predict try answer-with)))

(define RULES
  (hash 'odd-one-out '(least-shared-features side-with-the-group)
        'card-decks '(stay-after-a-gain-switch-after-a-loss prefer-the-best-average-so-far avoid-decks-with-a-big-loss)
        'presidential-vote '(side-with-the-group)
        'financial-satisfaction '(compare-with-own-past compare-income-with-the-middle side-with-the-group)
        'self-description '(use-the-related-statement side-with-the-group)))

(define (clauses form head) (filter (lambda (c) (and (pair? c) (eq? (car c) head))) form))
(define (one form head) (let ([c (clauses form head)]) (if (null? c) #f (car c))))
(define (need form head) (or (one form head) (fail "missing (~a ...)" head)))

(define (check-program p)
  (unless (and (pair? p) (eq? (car p) 'decision)) (fail "a program starts with (decision KIND ...)"))
  (define kind (cadr p))
  (unless (hash-has-key? ALLOWED kind) (fail "unknown decision kind: ~a" kind))
  (for ([c (cddr p)])
    (unless (and (pair? c) (memq (car c) (hash-ref ALLOWED kind)))
      (fail "unknown clause in ~a: ~s" kind (if (pair? c) (car c) c))))
  (define tried (cdr (need p 'try)))
  (for ([r tried]) (unless (memq r (hash-ref RULES kind)) (fail "unknown rule for ~a: ~a" kind r)))
  (values kind tried))

;; ------------------------------------------------------------------ results

(define (verdict rule answer why [uses '()])
  (hasheq 'rule (~a rule) 'answer (if answer (~a answer) (json-null)) 'why why 'uses (map ~a uses)))
(define (answer-of v) (let ([a (hash-ref v 'answer)]) (and (string? a) a)))

(define (first-single-answer verdicts)
  (or (for/first ([v verdicts] #:when (answer-of v)) (cons (answer-of v) (hash-ref v 'rule))) (cons #f #f)))

(define (decision-result label options verdicts picked note)
  (hasheq 'label label 'options (map ~a options) 'rules verdicts
          'answer (if (car picked) (car picked) (json-null)) 'answered_by (if (cdr picked) (cdr picked) (json-null))
          'note note))

(define (argmax-all f xs)
  (define best (apply max (map f xs)))
  (filter (lambda (x) (= (f x) best)) xs))

;; ------------------------------------------------------------------ odd one out

(define (odd-one-out p tried)
  (define concepts (for/hash ([k (clauses p 'knows)]) (values (cadr k) (for/hash ([f (cddr k)]) (values (car f) (cadr f))))))
  (define group (one p 'group))
  (define trials
    (if (pair? (clauses p 'trial))
        (for/list ([t (clauses p 'trial)]) (cons (format "trial ~a" (cadr t)) (cdr (need t 'choose-from))))
        (list (cons "the triplet" (cdr (need p 'choose-from))))))
  (for/list ([t trials])
    (define options (cdr t))
    (for ([o options]) (unless (hash-has-key? concepts o) (fail "nothing is known about ~a" o)))
    (define verdicts
      (for/list ([r tried])
        (case r
          [(least-shared-features)
           (define (shared a b)
             (for/sum ([(k v) (hash-ref concepts a)])
               (if (equal? v (hash-ref (hash-ref concepts b) k #f)) 1 0)))
           (define (total o) (for/sum ([x options] #:unless (eq? x o)) (shared o x)))
           (define lowest (argmax-all (lambda (o) (- (total o))) options))
           (verdict r (and (= 1 (length lowest)) (car lowest))
                    (string-append
                     (string-join (for/list ([o options]) (format "~a shares ~a features with the other two" o (total o))) "; ")
                     (if (= 1 (length lowest)) "" (format "; tie between ~a" (string-join (map ~a lowest) " and "))))
                    options)]
          [(side-with-the-group)
           (cond
             [(not group) (verdict r #f "no group saw this triplet")]
             [else
              (define picks (for/hash ([x (cddr group)] #:when (eq? (car x) 'picked)) (values (cadr x) (caddr x))))
              (define most (argmax-all (lambda (o) (hash-ref picks o 0)) options))
              (verdict r (and (= 1 (length most)) (car most))
                       (format "~a: ~a" (cadr group)
                               (string-join (for/list ([o options]) (format "~a ~a" o (hash-ref picks o 0))) ", "))
                       (list 'group))])])))
    (decision-result (car t) options verdicts (first-single-answer verdicts)
                     "answer: the first rule, in the order tried, that gives a single answer")))

;; ------------------------------------------------------------------ card decks

(define (card-decks p tried)
  (define ctx (call-with-input-file (build-path here "data" (format "~a-context.json" (cadr (need p 'sample)))) read-json))
  (define decks (cdr (need p 'choose-from)))
  (define trials (for/list ([t (hash-ref ctx 'trials)])
                   (list (hash-ref t 'trial) (string->symbol (hash-ref t 'deck)) (hash-ref t 'won) (hash-ref t 'lost))))
  (define reads (one p 'reads))
  (unless (and reads (equal? (cdr reads) '(big-loss as more-than-twice-the-usual-win)))
    (fail "card-decks needs (reads big-loss as more-than-twice-the-usual-win)"))
  (define (history t) (filter (lambda (x) (< (first x) t)) trials))       ; only trials before t
  (define (average-net h d)
    (define xs (filter (lambda (x) (eq? (second x) d)) h))
    (and (pair? xs) (/ (for/sum ([x xs]) (- (third x) (fourth x))) (length xs))))
  (define (best-average h ds)
    (define tried-ds (filter (lambda (d) (average-net h d)) ds))
    (if (null? tried-ds) (car ds) (car (argmax-all (lambda (d) (average-net h d)) tried-ds))))
  (define (big-loss? h d)
    (define xs (filter (lambda (x) (eq? (second x) d)) h))
    (define usual-win (/ (for/sum ([x xs]) (third x)) (max 1 (length xs))))
    (for/or ([x xs]) (> (fourth x) (* 2 usual-win))))
  (define (rule-answer r t)
    (define h (history t))
    (case r
      [(stay-after-a-gain-switch-after-a-loss)
       (define last (last-or-false h))
       (cond [(not last) (values (car decks) "no earlier trial: first deck")]
             [(>= (- (third last) (fourth last)) 0)
              (values (second last) (format "trial ~a gave ~a net: stay with ~a" (first last) (- (third last) (fourth last)) (second last)))]
             [else (define d (best-average h (remove (second last) decks)))
                   (values d (format "trial ~a lost ~a net: switch to the best other deck so far, ~a"
                                     (first last) (- (fourth last) (third last)) d))])]
      [(prefer-the-best-average-so-far)
       (define d (best-average h decks))
       (values d (format "best average so far: ~a (~a per card)" d (~r (or (average-net h d) 0) #:precision 1)))]
      [(avoid-decks-with-a-big-loss)
       (define safe (filter (lambda (d) (and (average-net h d) (not (big-loss? h d)))) decks))
       (define d (best-average h (if (null? safe) decks safe)))
       (values d (format "decks with no big loss so far: ~a; best of them: ~a"
                         (if (null? safe) "none" (string-join (map ~a safe) ", ")) d))]))
  (define (last-or-false h) (and (pair? h) (last h)))
  ;; choose the rule that best replays trials A..B, using only earlier trials each time
  (define aw (need p 'answer-with))
  (define replay-range (match-range (cdr aw) '(the rule that best replays trials) 'answer-with))
  (define replay-scores
    (for/list ([r tried])
      (cons r (for/sum ([t (in-range (car replay-range) (add1 (cdr replay-range)))])
                (define-values (a _) (rule-answer r t))
                (if (eq? a (second (list-ref trials (sub1 t)))) 1 0)))))
  (define chosen (car (argmax-all cdr replay-scores)))
  (define predict-range (match-range (cdr (need p 'predict)) '(trials) 'predict))
  (hasheq 'replay (for/list ([s replay-scores]) (hasheq 'rule (~a (car s)) 'replayed (cdr s)
                                                        'of (add1 (- (cdr replay-range) (car replay-range)))))
          'chosen_rule (~a (car chosen))
          'decisions
          (for/list ([t (in-range (car predict-range) (add1 (cdr predict-range)))])
            (define verdicts (for/list ([r tried]) (define-values (a why) (rule-answer r t)) (verdict r a why (list 'earlier-trials))))
            (decision-result (format "trial ~a" t) decks verdicts
                             (cons (answer-of (findf (lambda (v) (equal? (hash-ref v 'rule) (~a (car chosen)))) verdicts)) (~a (car chosen)))
                             (format "answer: ~a, the rule that best replayed trials ~a-~a" (car chosen) (car replay-range) (cdr replay-range))))))

(define (match-range xs prefix who)
  (define n (length prefix))
  (unless (and (>= (length xs) (+ n 3)) (equal? (take xs n) prefix) (eq? (list-ref xs (+ n 1)) 'to))
    (fail "expected (~a ~a A to B)" who (string-join (map ~a prefix) " ")))
  (cons (list-ref xs n) (list-ref xs (+ n 2))))

;; ------------------------------------------------------------------ presidential vote

(define (group-shares g)
  (for/hash ([x (cddr g)] #:when (eq? (car x) 'share)) (values (cadr x) (caddr x))))
(define (group-people g) (let ([x (one g 'people)]) (if x (cadr x) 0)))

(define (presidential-vote p tried)
  (define options (cdr (need p 'choose-from)))
  (define groups (clauses p 'group))
  (define reads (one p 'reads))
  (define min-people (let ([x (and reads (one (cdr reads) 'at-least))]) (if x (cadr x) (fail "reads most-people-like-me needs (at-least N people)"))))
  (define majority (let ([x (and reads (one (cdr reads) 'more-than))]) (if x (cadr x) (fail "reads most-people-like-me needs (more-than FRACTION)"))))
  (define (group-answer g)
    (define s (group-shares g))
    (define top (argmax-all (lambda (o) (hash-ref s o 0)) options))
    (cond [(< (group-people g) min-people) (values #f (format "~a: only ~a people" (cadr g) (group-people g)))]
          [(or (> (length top) 1) (<= (hash-ref s (car top) 0) majority))
           (values #f (format "~a: no option above ~a" (cadr g) majority))]
          [else (values (car top) (format "~a (~a people): ~a ~a" (cadr g) (group-people g) (car top) (hash-ref s (car top))))]))
  (define per-group
    (for/list ([g groups]) (define-values (a why) (group-answer g)) (verdict (format "side-with-the-group: ~a" (cadr g)) a why (list 'group))))
  (list (decision-result "2020 vote" options per-group (first-single-answer per-group)
                         "answer: the most specific group, in the order listed, that has a clear majority")))

;; ------------------------------------------------------------------ financial satisfaction

(define (financial-satisfaction p tried)
  (define options (cdr (need p 'choose-from)))           ; ordered from most to least satisfied
  (define knows (for/hash ([k (cdr (need p 'knows))]) (values (car k) (cadr k))))
  (define pop (for/hash ([k (cdr (need p 'population))]) (values (car k) (cdr k))))
  (define g (need p 'group))
  (define (group-mode) (let* ([s (group-shares g)] [top (argmax-all (lambda (o) (hash-ref s o 0)) options)])
                         (and (= 1 (length top)) (car top))))
  (define (step o k) (list-ref options (max 0 (min (sub1 (length options)) (+ (index-of options o) k)))))
  (define verdicts
    (for/list ([r tried])
      (case r
        [(side-with-the-group)
         (verdict r (group-mode) (format "most common answer in ~a (~a people)" (cadr g) (group-people g)) (list 'group))]
        [(compare-with-own-past)
         (define lately (hash-ref knows 'financial-situation-lately #f))
         (define base (group-mode))
         (cond [(or (not lately) (not base)) (verdict r #f "no statement about how finances changed lately")]
               [else (define k (case lately [(better) -1] [(worse) 1] [else 0]))
                     (verdict r (step base k)
                              (format "finances got ~a lately: one step ~a the group's usual answer (~a)" lately
                                      (case lately [(better) "above"] [(worse) "below"] [else "at"]) base)
                              (list 'financial-situation-lately 'group))])]
        [(compare-income-with-the-middle)
         (define brackets (hash-ref pop 'income-brackets-in-order))
         (define mine (index-of brackets (hash-ref knows 'income)))
         (define middle (index-of brackets (car (hash-ref pop 'median-income))))
         (unless (and mine middle) (fail "income or median income is not among the listed brackets"))
         (define d (- mine middle))
         (verdict r (cond [(>= d 2) (first options)] [(<= d -2) (last options)] [else (second options)])
                  (format "income is ~a bracket~a ~a the middle one" (abs d) (if (= 1 (abs d)) "" "s") (if (>= d 0) "above" "below"))
                  (list 'income 'median-income))])))
  (list (decision-result "financial satisfaction" options verdicts (first-single-answer verdicts)
                         "answer: the first rule, in the order tried (most specific first), that gives an answer")))

;; ------------------------------------------------------------------ self-description

(define (self-description p tried)
  (define rated (for/hash ([k (cdr (need p 'knows))]) (values (cadr k) (caddr k))))
  (define related (for/hash ([r (clauses p 'related)]) (values (cadr r) (cons (caddr r) (cadddr r)))))
  (define checks (for/list ([c (clauses p 'check)]) (list (cadr c) (caddr c) (cadddr c))))
  (define group (need p 'group))
  (define (consistent? c)
    (define a (hash-ref rated (first c) #f)) (define b (hash-ref rated (third c) #f))
    (unless (and a b) (fail "check needs both ratings: ~a / ~a" (first c) (third c)))
    (<= (abs (- a (- 6 b))) 1))
  (define n-consistent (count consistent? checks))
  (define aw (cdr (need p 'answer-with)))
  (unless (and (= (length aw) 9) (eq? (list-ref aw 0) 'use-the-related-statement) (eq? (list-ref aw 1) 'if)
               (eq? (list-ref aw 2) 'at-least) (eq? (list-ref aw 4) 'of) (eq? (list-ref aw 6) 'checks)
               (eq? (list-ref aw 7) 'otherwise))
    (fail "expected (answer-with use-the-related-statement if at-least K of N checks otherwise side-with-the-group)"))
  (define trust? (>= n-consistent (list-ref aw 3)))
  (define (group-mode stmt)
    (define g (for/first ([x (cddr group)] #:when (and (eq? (car x) 'statement) (equal? (cadr x) stmt))) x))
    (and g (let* ([s (for/hash ([y (cddr g)]) (values (cadr y) (caddr y)))]
                  [top (argmax-all (lambda (k) (hash-ref s k 0)) (hash-keys s))])
             (and (= 1 (length top)) (car top)))))
  (for/list ([stmt (cdr (need p 'predict))])
    (define verdicts
      (for/list ([r tried])
        (case r
          [(use-the-related-statement)
           (define rel (hash-ref related stmt #f))
           (define partner-rating (and rel (hash-ref rated (cdr rel) #f)))
           (cond [(not partner-rating) (verdict r #f "no related statement was rated")]
                 [(eq? (car rel) 'opposite-of)
                  (verdict r (- 6 partner-rating) (format "opposite of \"~a\", rated ~a: 6 - ~a" (cdr rel) partner-rating partner-rating) (list (cdr rel)))]
                 [else (verdict r partner-rating (format "same meaning as \"~a\", rated ~a" (cdr rel) partner-rating) (list (cdr rel)))])]
          [(side-with-the-group)
           (define m (group-mode stmt))
           (verdict r m (format "most common rating in ~a" (cadr group)) (list 'group))])))
    (define wanted (if trust? "use-the-related-statement" "side-with-the-group"))
    (define v (findf (lambda (v) (equal? (hash-ref v 'rule) wanted)) verdicts))
    (decision-result stmt '(1 2 3 4 5) verdicts (cons (and v (answer-of v)) wanted)
                     (format "~a of ~a check pairs answered as opposites: ~a" n-consistent (length checks)
                             (if trust? "use the related statement" "side with the group")))))

;; ------------------------------------------------------------------ main

(with-handlers ([exn:fail? (lambda (e) (write-json (hasheq 'status "rejected" 'reason (exn-message e))) (newline) (exit 1))])
  (define p (read))
  (define-values (kind tried) (check-program p))
  (define body
    (case kind
      [(odd-one-out) (hasheq 'decisions (odd-one-out p tried))]
      [(card-decks) (card-decks p tried)]
      [(presidential-vote) (hasheq 'decisions (presidential-vote p tried))]
      [(financial-satisfaction) (hasheq 'decisions (financial-satisfaction p tried))]
      [(self-description) (hasheq 'decisions (self-description p tried))]))
  (write-json (hash-set* body 'status "ok" 'kind (~a kind) 'question (let ([a (one p 'asks)]) (if a (cadr a) ""))))
  (newline))
