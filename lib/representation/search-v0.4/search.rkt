#lang racket/base
;; Decision search DSL, grammar v0.4 (see GRAMMAR.md). v0.3 revised after design/search-v2.4/GRAMMAR-v0.2-REVIEW.md:
;;  - meanings have named, sourced readings in the library; a program only selects them and binds literal values;
;;  - unknown (missing evidence) is a value of its own and propagates; answers outside the options are invalid;
;;  - events are sorted by their declared order; replay may not use the predicted trials;
;;  - scale mirroring works on positions; relations must be declared in the library; checks read their relation;
;;  - every expression is validated before anything runs; traces keep the data each answer used.
;; Rules, measures, meanings and relations live in library/*.dsl, never in this interpreter.

(require json racket/list racket/string racket/format racket/runtime-path)
(provide run-forms)
(define-runtime-path here ".")
(define (fail fmt . args) (raise-user-error 'program (apply format fmt args)))

;; ------------------------------------------------------------------ values: unknown and nothing

(struct unk (why) #:transparent)          ; missing evidence; `why` lists what is missing
(struct nothing ())                        ; an empty aggregate (e.g. the average of no draws): no value, not missing
(define NOTHING (nothing))
(define (merge-unk . vs) (unk (remove-duplicates (append* (for/list ([v vs] #:when (unk? v)) (unk-why v))))))
(define (any-unk vs) (and (ormap unk? vs) (apply merge-unk vs)))
(define (falsy? v) (or (not v) (nothing? v)))   ; nothing counts as false in a condition

;; trace: scores compared and values named; uses: data looked up; missing: what was needed and absent
(define current-trace (make-parameter #f))
(define current-uses (make-parameter #f))
(define (push! p x) (let ([b (p)]) (when b (set-box! b (append (unbox b) (list x))))))
(define (note! fmt . args) (push! current-trace (apply format fmt args)))
(define (show v)
  (cond [(unk? v) (format "unknown (~a)" (string-join (unk-why v) ", "))]
        [(nothing? v) "nothing"]
        [(and (real? v) (integer? v)) (~a (inexact->exact v))]
        [(and (rational? v) (exact? v)) (~r v #:precision 1)]
        [(real? v) (~r v #:precision 3)]
        [(hash? v) (string-append "(" (string-join (for/list ([k (sort (hash-keys v) (lambda (a b) (string<? (~a a) (~a b))))])
                                                     (format "~a ~a" k (show (hash-ref v k)))) ", ") ")")]
        [(list? v) (string-join (map show v) ", ")]
        [else (~a v)]))

(define (clauses form head) (filter (lambda (c) (and (pair? c) (eq? (car c) head))) form))
(define (one form head) (let ([c (clauses form head)]) (if (null? c) #f (car c))))
(define (need form head) (or (one form head) (fail "missing (~a ...)" head)))

;; ------------------------------------------------------------------ library

(struct library (measures meanings rules relations))
;; meanings: name -> (hash 'params (list) 'readings (list of reading)); reading: hash name given source body
(define (load-library name)
  (define path (if (string? name) (path->complete-path name) (build-path here "library" (format "~a.dsl" name))))
  (unless (file-exists? path) (fail "no library named ~a" name))
  (define form (call-with-input-file path read))
  (for ([c (cddr form)]) (unless (and (pair? c) (memq (car c) '(measure meaning rule relation))) (fail "unknown library form: ~s" c)))
  (define (source-of f what) (let ([s (one f 'source)]) (if (and s (string? (cadr s))) (cadr s) (fail "~a needs (source \"...\")" what))))
  (define measures (for/hash ([d (clauses form 'measure)]) (values (car (cadr d)) (cons (cdr (cadr d)) (last d)))))
  (define meanings
    (for/hash ([m (clauses form 'meaning)])
      (define rs (clauses (cddr m) 'reading))
      (when (null? rs) (fail "meaning ~a has no (reading ...)" (car (cadr m))))
      (values (car (cadr m))
              (hasheq 'params (cdr (cadr m))
                      'readings (for/list ([r rs])
                                  (hasheq 'name (cadr r)
                                          'given (let ([g (one r 'given)]) (if g (cdr g) '()))
                                          'source (source-of r (format "reading ~a" (cadr r)))
                                          'body (last r)))))))
  (define rules
    (for/hash ([r (clauses form 'rule)])
      (values (cadr r) (hasheq 'says (cadr (need r 'says)) 'source (source-of r (format "rule ~a" (cadr r)))
                               'needs (let ([n (one r 'needs)]) (if n (cdr n) '())) 'answer (cadr (need r 'answer))))))
  (define relations (for/hash ([r (clauses form 'relation)]) (values (cadr r) (source-of r (format "relation ~a" (cadr r))))))
  (define lib (library measures meanings rules relations))
  ;; validate every body, including branches that may never run
  (for ([(n d) measures]) (validate (cdr d) lib (format "measure ~a" n)))
  (for* ([(n m) meanings] [r (hash-ref m 'readings)]) (validate (hash-ref r 'body) lib (format "reading ~a of ~a" (hash-ref r 'name) n)))
  (for ([(n r) rules]) (for ([x (hash-ref r 'needs)]) (validate x lib (format "rule ~a" n))) (validate (hash-ref r 'answer) lib (format "rule ~a" n)))
  lib)

;; ------------------------------------------------------------------ static validation

(define NAMES '(the-group the-scale person population item option no-answer))
(define (validate e lib where)
  (define (v x) (validate x lib where))
  (define (bad fmt . args) (fail "~a: ~a" where (apply format fmt args)))
  (define (shape! want) (unless (and (= (length (cdr e)) (length want)) (for/and ([x (cdr e)] [w want]) (or (eq? w '_) (eq? x w))))
                          (bad "expected ~s, got ~s" (cons (car e) want) e)))
  (cond
    [(not (pair? e)) (void)]
    [else
     (define h (car e)) (define a (cdr e))
     (case h
       [(the) (cond [(and (= (length a) 5) (eq? (car a) 'share)) (shape! '(share of _ in _)) (v (caddr a)) (v (list-ref a 4))]
                    [(and (pair? a) (eq? (car a) 'option))
                     (unless (and (>= (length a) 5) (eq? (list-ref a 1) 'with) (eq? (list-ref a 2) 'the) (memq (list-ref a 3) '(most least)))
                       (bad "expected (the option with the most|least SCORE ...)"))
                     (v (list-ref a 4))
                     (let loop ([r (list-tail a 5)])
                       (cond [(null? r) (void)]
                             [(memq (car r) '(among otherwise-among)) (when (null? (cdr r)) (bad "~a needs a list" (car r))) (v (cadr r)) (loop (cddr r))]
                             [(equal? (take-safe r 5) '(breaking ties by listed order)) (loop (list-tail r 5))]
                             [else (bad "unknown word in (the option with ...): ~s" (car r))]))]
                    [(and (= (length a) 3) (eq? (cadr a) 'of)) (v (caddr a))]
                    [else (bad "unknown form (the ~s ...)" (and (pair? a) (car a)))])]
       [(options) (unless (or (null? a) (and (= 2 (length a)) (eq? (car a) 'except))) (bad "expected (options) or (options except X)"))
                  (for-each v a)]
       [(option) (shape! '(number _)) (v (cadr a))]
       [(last) (shape! '(option))]
       [(earlier) (shape! '(events))]
       [(latest earliest not) (shape! '(_)) (v (car a))]
       [(fields) (shape! '(of _)) (v (cadr a))]
       [(all) (unless (and (= 1 (length a)) (memq (car a) '(check group))) (bad "expected (all check) or (all group)"))]
       [(largest) (shape! '(share in _)) (v (caddr a))]
       [(list) (for ([x a]) (unless (or (symbol? x) (number? x) (string? x)) (bad "(list ...) holds names, not expressions")))]
       [(is more-than less-than at-least at-most minus plus times distance both either) (shape! '(_ _)) (for-each v a)]
       [(those count any none) (shape! '(_ in _ where _)) (v (caddr a)) (v (list-ref a 4))]
       [(total average) (shape! '(_ for _ in _)) (v (car a)) (v (list-ref a 4))]
       [(position-of) (shape! '(_ in _)) (v (car a)) (v (caddr a))]
       [(one-step) (unless (and (= 2 (length a)) (memq (car a) '(earlier-than later-than))) (bad "expected (one-step earlier-than|later-than X)")) (v (cadr a))]
       [(mirror) (shape! '(_ on the-scale)) (v (car a))]
       [(if) (shape! '(_ _ _)) (for-each v a)]
       [(cond) (for ([c a]) (unless (and (pair? c) (= 2 (length c))) (bad "a cond clause is (CONDITION RESULT)"))
                 (unless (eq? (car c) 'otherwise) (v (car c))) (v (cadr c)))]
       [(with) (unless (and (= 2 (length a)) (pair? (car a)) (= 2 (length (car a))) (symbol? (caar a))) (bad "expected (with (NAME EXPRESSION) BODY)"))
               (v (cadar a)) (v (cadr a))]
       [(result-of) (unless (and (= 1 (length a)) (hash-has-key? (library-rules lib) (car a))) (bad "result-of names no rule: ~s" a))]
       [(applies) (unless (and (pair? a) (hash-has-key? (library-meanings lib) (car a))) (bad "applies names no meaning: ~s" a))
                  (define m (hash-ref (library-meanings lib) (car a)))
                  (unless (= (length (cdr a)) (length (hash-ref m 'params))) (bad "~a takes ~a value(s)" (car a) (length (hash-ref m 'params))))
                  (for-each v (cdr a))]
       [else
        (cond [(hash-has-key? (library-measures lib) h)
               (unless (= (length a) (length (car (hash-ref (library-measures lib) h)))) (bad "~a takes ~a value(s)" h (length (car (hash-ref (library-measures lib) h)))))
               (for-each v a)]
              [(hash-has-key? (library-meanings lib) h) (bad "a meaning is used through (applies ~a ...)" h)]
              [else (bad "unknown operation: ~a" h)])])]))
(define (take-safe l n) (if (>= (length l) n) (take l n) l))

;; ------------------------------------------------------------------ what one decision sees

(struct situation (options scale person population things groups group checks events now item readings choice lib
                   [cache #:mutable]))

(define (record fields) (for/hash ([f fields]) (values (car f) (if (= 2 (length f)) (cadr f) (cdr f)))))

(define (group-record g)
  (define body (cddr g))
  (define picks (clauses body 'picked))
  (define total (for/sum ([x picks]) (caddr x)))
  (define base
    (hasheq 'name (cadr g) 'by (let ([b (one body 'by)]) (if b (cdr b) '())) 'about (let ([a (one body 'about)]) (and a (cadr a)))
            'people (if (pair? picks) total (let ([p (one body 'people)]) (if p (cadr p) 0)))
            'shares (if (pair? picks)
                        (for/hash ([x picks]) (values (cadr x) (/ (caddr x) total)))
                        (for/hash ([x (clauses body 'share)]) (values (cadr x) (caddr x))))))
  (for/fold ([r base]) ([f body] #:when (and (pair? f) (not (memq (car f) '(by about people picked share))) (= 2 (length f))))
    (hash-set r (car f) (cadr f))))

;; ------------------------------------------------------------------ evaluation

(define (ev e env s)
  (define (go x) (ev x env s))
  (cond
    [(or (number? e) (string? e) (boolean? e)) e]
    [(symbol? e)
     (cond [(hash-has-key? env e) (hash-ref env e)]
           [(eq? e 'no-answer) #f]
           [(eq? e 'the-group) (or (situation-group s) (unk (list "a group")))]
           [(eq? e 'the-scale) (situation-scale s)]
           [(eq? e 'person) (situation-person s)]
           [(eq? e 'population) (situation-population s)]
           [(eq? e 'item) (situation-item s)]
           [else e])]
    [else
     (define h (car e))
     (define args (cdr e))
     (case h
       [(the)
        (cond [(eq? (car args) 'share)
               (let ([g (go (list-ref args 4))] [o (go (caddr args))]) (or (any-unk (list g o)) (hash-ref (hash-ref g 'shares) o 0)))]
              [(eq? (car args) 'option) (choose-option args env s)]
              [else (field (let ([f (car args)]) (if (hash-has-key? env f) (hash-ref env f) f)) (go (caddr args)) (caddr args) s)])]
       [(options) (if (null? args) (situation-options s)
                      (let ([x (go (cadr args))]) (if (unk? x) x (remove x (situation-options s)))))]
       [(option) (let ([n (go (cadr args))]) (if (and (exact-positive-integer? n) (<= n (length (situation-options s))))
                                                 (list-ref (situation-options s) (sub1 n)) (unk (list (format "option number ~a" n)))))]
       [(last) (last (situation-options s))]
       [(earlier) (situation-events s)]
       [(latest earliest) (let ([l (go (car args))]) (cond [(unk? l) l] [(pair? l) ((if (eq? h 'latest) last car) l)] [else NOTHING]))]
       [(fields) (let ([x (go (cadr args))]) (if (unk? x) x (let ([r (as-record x s)]) (if r (sort (hash-keys r) symbol<?) (unk (list (format "a thing named ~a" x)))))))]
       [(all) (if (eq? (car args) 'check) (situation-checks s) (situation-groups s))]
       [(largest) (let ([g (go (caddr args))]) (if (unk? g) g (apply max 0 (hash-values (hash-ref g 'shares)))))]
       [(list) args]
       ;; compare and calculate: unknown in, unknown out; nothing cannot be compared
       [(is) (let ([a (go (car args))] [b (go (cadr args))]) (or (any-unk (list a b)) (equal? a b)))]
       [(more-than less-than at-least at-most minus plus times distance)
        (let ([a (go (car args))] [b (go (cadr args))])
          (cond [(any-unk (list a b))]
                [(not (and (real? a) (real? b))) (unk (list (format "a number for ~a (got ~a and ~a)" h (show a) (show b))))]
                [else (case h [(more-than) (> a b)] [(less-than) (< a b)] [(at-least) (>= a b)] [(at-most) (<= a b)]
                        [(minus) (- a b)] [(plus) (+ a b)] [(times) (* a b)] [(distance) (abs (- a b))])]))]
       [(both) (let ([a (go (car args))] [b (go (cadr args))])
                 (cond [(or (falsy? a) (falsy? b)) #f] [(any-unk (list a b))] [else #t]))]
       [(either) (let ([a (go (car args))] [b (go (cadr args))])
                   (cond [(or (and (not (unk? a)) (not (falsy? a))) (and (not (unk? b)) (not (falsy? b)))) #t] [(any-unk (list a b))] [else #f]))]
       [(not) (let ([a (go (car args))]) (if (unk? a) a (falsy? a)))]
       ;; collections: an unknown condition or value makes the result unknown
       [(those count any none)
        (define l (go (caddr args)))
        (cond [(unk? l) l]
              [else
               (define tests (for/list ([x l]) (cons x (ev (list-ref args 4) (hash-set env (car args) x) s))))
               (define u (any-unk (map cdr tests)))
               (cond [(and u (memq h '(those count))) u]
                     [else (define kept (for/list ([t tests] #:unless (or (unk? (cdr t)) (falsy? (cdr t)))) (car t)))
                           (case h
                             [(those) kept] [(count) (length kept)]
                             [(any) (cond [(pair? kept) #t] [u u] [else #f])]
                             [(none) (cond [(pair? kept) #f] [u u] [else #t])])])])]
       [(total average)
        (define l (go (list-ref args 4)))
        (cond [(unk? l) l]
              [else (define vals (for/list ([x l]) (ev (car args) (hash-set env (caddr args) x) s)))
                    (cond [(any-unk vals)]
                          [(ormap nothing? vals) NOTHING]
                          [(not (andmap real? vals)) (unk (list (format "numbers to ~a" h)))]
                          [(eq? h 'total) (apply + vals)]
                          [(null? vals) NOTHING]
                          [else (/ (apply + vals) (length vals))])])]
       ;; ordered scales, by position
       [(position-of) (let ([x (go (car args))] [l (go (caddr args))])
                        (cond [(any-unk (list x l))] [(index-of l x)] [else (unk (list (format "~a in the list" (show x))))]))]
       [(one-step) (let* ([os (situation-options s)] [x (go (cadr args))])
                     (cond [(unk? x) x]
                           [(index-of os x) => (lambda (i) (list-ref os (max 0 (min (sub1 (length os)) ((if (eq? (car args) 'earlier-than) sub1 add1) i)))))]
                           [else (unk (list (format "~a among the options" (show x))))]))]
       [(mirror) (let* ([r (go (car args))] [sc (situation-scale s)])
                   (cond [(unk? r) r]
                         [(null? sc) (unk (list "a scale"))]
                         [(index-of sc r) => (lambda (i) (list-ref sc (- (length sc) 1 i)))]
                         [else (unk (list (format "~a on the scale" (show r))))]))]
       ;; conditions and naming: an unknown condition decides nothing
       [(if) (let ([c (go (car args))]) (cond [(unk? c) c] [(not (falsy? c)) (go (cadr args))] [else (go (caddr args))]))]
       [(cond) (let loop ([cs args])
                 (cond [(null? cs) #f]
                       [(eq? (caar cs) 'otherwise) (go (cadar cs))]
                       [else (let ([c (go (caar cs))]) (cond [(unk? c) c] [(not (falsy? c)) (go (cadar cs))] [else (loop (cdr cs))]))]))]
       [(with) (let ([v (go (cadr (car args)))])
                 (unless (pair? v) (note! "~a = ~a" (car (car args)) (show v)))
                 (ev (cadr args) (hash-set env (car (car args)) v) s))]
       [(result-of) (rule-answer (car args) s)]
       [(applies) (apply-meaning (car args) (map go (cdr args)) s)]
       [else (let ([def (hash-ref (library-measures (situation-lib s)) h)])
               (ev (cdr def) (for/hash ([p (car def)] [v (map go args)]) (values p v)) s))])]))

(define (as-record x s)
  (cond [(hash? x) x] [(or (symbol? x) (string? x)) (hash-ref (situation-things s) x #f)] [else #f]))

(define (field f x source-expr s)
  (cond [(unk? x) x]
        [else
         (define r (as-record x s))
         (define v (and r (hash-ref r f #f)))
         (cond [v (push! current-uses (format "the ~a of ~a = ~a" f (show-name x source-expr) (show v))) v]
               [else (unk (list (format "the ~a of ~a" f (show-name x source-expr))))])]))
(define (show-name x src)
  (cond [(memq src '(person population the-group)) src]
        [(hash? x) (cond [(hash-ref x 'name #f) => values] [(hash-ref x 'trial #f) => (lambda (t) (format "trial ~a" t))] [else "a record"])]
        [else x]))

(define (apply-meaning name vals s)
  (define m (hash-ref (library-meanings (situation-lib s)) name))
  (define alts (hash-ref (situation-readings s) name (lambda () (list (list (car (hash-ref m 'readings)) '()))))) ; default: first reading
  (define chosen (list-ref alts (hash-ref (situation-choice s) name 0)))
  (define reading (car chosen))
  (define env0 (for/fold ([env (for/hash ([p (hash-ref m 'params)] [v vals]) (values p v))])
                        ([g (hash-ref reading 'given)] [v (cadr chosen)])
                (hash-set env g v)))
  (if (< (length (cadr chosen)) (length (hash-ref reading 'given)))
      (unk (list (format "values for reading ~a of ~a, chosen with (reads ~a as ...)" (hash-ref reading 'name) name name)))
      (ev (hash-ref reading 'body) env0 s)))

(define (choose-option args env s)
  (define most? (eq? (list-ref args 3) 'most))
  (define score (list-ref args 4))
  (define rest (list-tail args 5))
  (define (opt key) (let ([m (memq key rest)]) (and m (cadr m))))
  (define by-order? (and (memq 'breaking rest) #t))
  (define (score-all cands)
    (for/list ([o cands]) (cons o (ev score (hash-set env 'option o) s))))
  (define first-list (if (opt 'among) (ev (opt 'among) env s) (situation-options s)))
  (cond
    [(unk? first-list) first-list]
    [else
     (when (opt 'among) (note! "among: ~a" (if (null? first-list) "none" (string-join (map ~a first-list) ", "))))
     (define scored0 (score-all first-list))
     (define scored (if (and (null? (filter (lambda (p) (real? (cdr p))) scored0)) (not (any-unk (map cdr scored0))) (opt 'otherwise-among))
                        (let ([l (ev (opt 'otherwise-among) env s)]) (if (unk? l) (list (cons #f l)) (score-all l)))
                        scored0))
     (define u (any-unk (map cdr scored)))
     (define pairs (filter (lambda (p) (real? (cdr p))) scored))
     (note! "~a: ~a" (if most? "most" "least")
            (if (null? scored) "nothing to compare" (string-join (for/list ([p scored] #:when (car p)) (format "~a ~a" (car p) (show (cdr p)))) ", ")))
     (cond [u u]
           [(null? pairs) (if (and by-order? (pair? first-list)) (car first-list) #f)]
           [else (define best (apply (if most? max min) (map cdr pairs)))
                 (define top (for/list ([p pairs] #:when (= (cdr p) best)) (car p)))
                 (cond [(= 1 (length top)) (car top)] [by-order? (car top)] [else (cons 'tie top)])])]))

;; ------------------------------------------------------------------ rules

(define (needs-status r s)
  (for/fold ([st 'ok]) ([n (hash-ref r 'needs)])
    (cond [(not (eq? st 'ok)) st]
          [else (define v (parameterize ([current-trace #f]) (ev n (hash) s)))
                (cond [(unk? v) v] [(or (not v) (nothing? v)) 'not-applicable] [else 'ok])])))

(define (rule-answer name s)
  (define cache (situation-cache s))
  (cond [(hash-has-key? cache name) (hash-ref cache name)]
        [else (define r (hash-ref (library-rules (situation-lib s)) name))
              (define t (box '())) (define u (box '()))
              (define n (parameterize ([current-uses u]) (needs-status r s)))
              (define a (parameterize ([current-trace t] [current-uses u])
                          (cond [(unk? n) n] [(eq? n 'not-applicable) #f] [else (ev (hash-ref r 'answer) (hash) s)])))
              (define checked (validate-answer a s))
              (set-situation-cache! s (hash-set* cache name checked (cons 'trace name) (unbox t) (cons 'uses name) (remove-duplicates (unbox u))
                                                 (cons 'needs name) n))
              (note! "~a gives ~a" name (describe checked))
              checked]))

;; an answer must be one of the options (or a tie among them)
(define (validate-answer a s)
  (define os (map ~a (situation-options s)))
  (cond [(or (not a) (unk? a) (nothing? a)) a]
        [(and (pair? a) (eq? (car a) 'tie)) a]
        [(member (~a a) os) a]
        [else (list 'invalid a)]))
(define (single a) (and a (not (unk? a)) (not (nothing? a)) (not (pair? a)) a))
(define (describe a) (cond [(single a) (show a)] [(unk? a) (show a)] [(and (pair? a) (eq? (car a) 'invalid)) (format "~a, not an option" (show (cadr a)))] [else "no single answer"]))

(define (status a s name)
  (define n (hash-ref (situation-cache s) (cons 'needs name) 'ok))
  (cond [(eq? n 'not-applicable) "not applicable"]
        [(unk? a) (format "unknown: needs ~a" (string-join (unk-why a) ", "))]
        [(and (pair? a) (eq? (car a) 'invalid)) (format "invalid: ~a is not an option" (show (cadr a)))]
        [(and (pair? a) (eq? (car a) 'tie)) (format "tie between ~a" (string-join (map ~a (cdr a)) " and "))]
        [(nothing? a) "no answer (nothing to compare)"]
        [(not a) "no answer"]
        [else "answers"]))

(define (verdict label s name)
  (define r (hash-ref (library-rules (situation-lib s)) name))
  (define a (rule-answer name s))
  (hasheq 'rule label 'answer (if (single a) (~a a) (json-null))
          'status (status a s name) 'source (hash-ref r 'source)
          'trace (hash-ref (situation-cache s) (cons 'trace name) '())
          'uses (hash-ref (situation-cache s) (cons 'uses name) '())
          'why (hash-ref r 'says)))

(define (decision-result label options verdicts answer by note)
  (hasheq 'label label 'options (map ~a options) 'rules verdicts 'answer (if answer (~a answer) (json-null))
          'answered_by (if by (~a by) (json-null)) 'note note))

;; ------------------------------------------------------------------ programs

(define CLAUSES '(uses asks options person thing group population events check reads try answer-with predict))
(define POLICIES '(first-rule-that-answers first-candidate-that-answers agreeing-rules the-rule-that-best-replays
                   most-detailed-group-first if))

(struct program (name lib tried policy readings options scale person population things groups checks events
                 order-field choice-field points))

(define (parse-program p)
  (unless (and (pair? p) (eq? (car p) 'decision) (symbol? (cadr p))) (fail "a program starts with (decision NAME ...)"))
  (for ([c (cddr p)]) (unless (and (pair? c) (memq (car c) CLAUSES)) (fail "unknown clause: ~s" (if (pair? c) (car c) c))))
  (define lib (load-library (cadr (need p 'uses))))
  (define tried (cdr (need p 'try)))
  (for ([r tried]) (unless (hash-has-key? (library-rules lib) r) (fail "rule not in the library: ~a" r)))
  (define policy (cadr (need p 'answer-with)))
  (unless (and (pair? policy) (memq (car policy) POLICIES)) (fail "unknown answer policy: ~s" policy))
  (when (eq? (car policy) 'if)
    (unless (= 4 (length policy)) (fail "expected (answer-with (if CONDITION RULE RULE))"))
    (validate (cadr policy) lib "answer policy")
    (for ([r (cddr policy)]) (unless (memq r tried) (fail "the answer policy names ~a, which is not in (try ...)" r))))
  ;; (reads WORD as READING ...): select admitted readings by name, most specific first; bind only literal values
  (let ([words (map cadr (clauses p 'reads))])
    (unless (= (length words) (length (remove-duplicates words))) (fail "one (reads WORD as ...) per word; list its readings there, most specific first")))
  (define readings
    (for/hash ([r (clauses p 'reads)])
      (unless (and (>= (length r) 4) (symbol? (cadr r)) (eq? (caddr r) 'as))
        (fail "expected (reads WORD as READING ...), naming readings from the library"))
      (define m (hash-ref (library-meanings lib) (cadr r) (lambda () (fail "~a is not a meaning in the library" (cadr r)))))
      (values (cadr r)
              (for/list ([sel (cdddr r)])
                (define-values (rname vals) (if (pair? sel) (values (car sel) (cdr sel)) (values sel '())))
                (define reading (or (findf (lambda (x) (eq? (hash-ref x 'name) rname)) (hash-ref m 'readings))
                                    (fail "~a has no reading named ~a in the library; a program selects readings, it cannot write new ones" (cadr r) rname)))
                (unless (= (length vals) (length (hash-ref reading 'given))) (fail "reading ~a takes ~a value(s)" rname (length (hash-ref reading 'given))))
                (for ([v vals]) (unless (or (number? v) (string? v) (symbol? v)) (fail "reading ~a is given literal values only, not ~s" rname v)))
                (list reading vals)))))
  (define oc (one p 'options))
  (define scale? (and oc (pair? (cdr oc)) (eq? (cadr oc) 'on-scale)))
  (define scale (if scale? (map car (cddr oc)) '()))
  (define declared (cond [(not oc) #f] [scale? scale] [else (cdr oc)]))
  (define things (for/hash ([t (clauses p 'thing)]) (values (cadr t) (record (cddr t)))))
  (for ([(n t) things] #:when (hash-has-key? t 'relation))
    (unless (hash-has-key? (library-relations lib) (hash-ref t 'relation)) (fail "relation ~a is not declared in the library" (hash-ref t 'relation))))
  (define checks (for/list ([c (clauses p 'check)])
                   (unless (hash-has-key? (library-relations lib) (caddr c)) (fail "check relation ~a is not declared in the library" (caddr c)))
                   (hasheq 'first (cadr c) 'relation (caddr c) 'second (cadddr c))))
  (define ev-clause (one p 'events))
  (define-values (events order-field choice-field)
    (if ev-clause
        (let* ([x (cdr ev-clause)] [get (lambda (k) (let ([m (memq k x)]) (and m (cadr m))))])
          (unless (and (get 'from) (get 'under) (get 'ordered-by) (get 'choice-in))
            (fail "expected (events from FILE under KEY ordered-by FIELD choice-in FIELD)"))
          (define raw (hash-ref (call-with-input-file (get 'from) read-json) (get 'under)))
          (define rows (for/list ([t raw]) (for/hasheq ([(k v) t]) (values k (if (and (eq? k (get 'choice-in)) (string? v)) (string->symbol v) v)))))
          (for ([r rows]) (unless (real? (hash-ref r (get 'ordered-by) #f)) (fail "an event has no ~a" (get 'ordered-by))))
          (define keys (map (lambda (r) (hash-ref r (get 'ordered-by))) rows))
          (unless (= (length keys) (length (remove-duplicates keys))) (fail "two events share the same ~a" (get 'ordered-by)))
          (values (sort rows < #:key (lambda (r) (hash-ref r (get 'ordered-by)))) (get 'ordered-by) (get 'choice-in)))
        (values '() #f #f)))
  (define pr (cdr (need p 'predict)))
  (define points
    (cond [(equal? pr '(once)) (list (list "the choice" declared #f #f))]
          [(and (pair? (car pr)) (eq? (caar pr) 'each) (eq? (cadar pr) 'trial))
           (define x (car pr))
           (unless events (fail "(predict (each trial ...)) needs (events ...)"))
           (for/list ([t (in-range (list-ref x 3) (add1 (list-ref x 5)))]) (list (format "trial ~a" t) declared t #f))]
          [(and (pair? (car pr)) (eq? (caar pr) 'each) (eq? (cadar pr) 'item))
           (for/list ([it (cdddr (car pr))])
             (if (pair? it) (list (string-join (map ~a it) ", ") it #f #f) (list (~a it) declared #f it)))]
          [else (fail "expected (predict once), (predict (each trial from A to B)) or (predict (each item in ...))")]))
  (for ([pt points]) (unless (second pt) (fail "no options for ~a" (first pt))))
  (when (eq? (car policy) 'the-rule-that-best-replays)
    (unless (and (= 5 (length policy)) (eq? (cadr policy) 'trials) (eq? (list-ref policy 3) 'to)) (fail "expected (the-rule-that-best-replays trials A to B)"))
    (define first-predicted (third (car points)))
    (unless (and first-predicted (< (list-ref policy 4) first-predicted))
      (fail "replaying trials ~a-~a would use trials the program predicts (from ~a)" (list-ref policy 2) (list-ref policy 4) first-predicted)))
  (program (cadr p) lib tried policy readings declared scale
           (record (let ([x (one p 'person)]) (if x (cdr x) '())))
           (record (let ([x (one p 'population)]) (if x (cdr x) '())))
           things (map group-record (clauses p 'group)) checks events order-field choice-field points))

(define (sit pg options now item [group 'default] [choice (hash)])
  (define groups (program-groups pg))
  (define g (if (eq? group 'default)
                (or (for/first ([g groups] #:when (and item (equal? (hash-ref g 'about) item))) g)
                    (for/first ([g groups] #:unless (hash-ref g 'about)) g))
                group))
  (situation options (program-scale pg) (program-person pg) (program-population pg) (program-things pg) groups g
             (program-checks pg)
             (let ([evs (program-events pg)]) (if now (filter (lambda (t) (< (hash-ref t (program-order-field pg)) now)) evs) evs))
             now item (program-readings pg) choice (program-lib pg) (hash)))

;; ---------- predicting

(define (predict pg)
  (define tried (program-tried pg))
  (define policy (program-policy pg))
  (define groups (program-groups pg))
  (define (verdicts s) (for/list ([r tried]) (verdict (~a r) s r)))
  (define (first-answer vs)
    (or (for/first ([v vs] #:when (string? (hash-ref v 'answer))) (cons (hash-ref v 'answer) (hash-ref v 'rule))) (cons #f #f)))
  (define replay
    (and (eq? (car policy) 'the-rule-that-best-replays)
         (for/list ([r tried])
           (cons r (for/sum ([t (in-range (list-ref policy 2) (add1 (list-ref policy 4)))])
                     (define actual (for/first ([e (program-events pg)] #:when (= (hash-ref e (program-order-field pg)) t)) (hash-ref e (program-choice-field pg))))
                     (if (equal? (single (rule-answer r (sit pg (program-options pg) t #f))) actual) 1 0))))))
  (define decisions
    (for/list ([pt (program-points pg)])
      (define-values (label options now item) (apply values pt))
      (define s (sit pg options now item))
      (case (car policy)
        [(first-rule-that-answers)
         (define vs (verdicts s)) (define fa (first-answer vs))
         (define skipped (for/list ([v (takef vs (lambda (v) (not (equal? (hash-ref v 'rule) (cdr fa)))))]
                                    #:when (string-prefix? (hash-ref v 'status) "unknown"))
                           (format "~a (~a)" (hash-ref v 'rule) (hash-ref v 'status))))
         (decision-result label options vs (car fa) (cdr fa)
                          (string-append "answer: the first rule, in the order tried, that gives a single answer"
                                         (if (null? skipped) "" (format "; skipped for missing evidence: ~a" (string-join skipped "; ")))))]
        [(first-candidate-that-answers)
         (define cs (candidates pg options now item))
         (define hit (for/first ([c cs] #:when (string? (hash-ref c 'answer))) c))
         (decision-result label options (map candidate->verdict cs) (and hit (hash-ref hit 'answer)) (and hit (hash-ref hit 'label))
                          "answer: the first candidate, in search order, that gives a single answer")]
        [(agreeing-rules)
         (define vs (verdicts s))
         (define answers (remove-duplicates (filter string? (map (lambda (v) (hash-ref v 'answer)) vs))))
         (decision-result label options vs (and (= 1 (length answers)) (car answers)) (and (= 1 (length answers)) "agreeing-rules")
                          (if (> (length answers) 1) (format "conflict: the rules give ~a" (string-join answers ", ")) "answer: what every answering rule agrees on"))]
        [(the-rule-that-best-replays)
         (define chosen (car (argmax cdr replay)))
         (define best (apply max (map cdr replay)))
         (define tied (for/list ([x replay] #:when (and (= (cdr x) best) (not (eq? (car x) chosen)))) (car x)))
         (decision-result label options (verdicts s) (single (rule-answer chosen s)) chosen
                          (string-append (format "answer: ~a, the rule that best replayed trials ~a-~a" chosen (list-ref policy 2) (list-ref policy 4))
                                         (if (null? tied) "" (format " (tied with ~a; the order of try decides)" (string-join (map ~a tied) ", ")))))]
        [(if)
         (define c (parameterize ([current-trace #f]) (ev (cadr policy) (hash) s)))
         (cond [(unk? c) (decision-result label options (verdicts s) #f #f (format "the policy's condition is unknown: needs ~a" (string-join (unk-why c) ", ")))]
               [else (define chosen (if c (caddr policy) (cadddr policy)))
                     (decision-result label options (verdicts s) (single (rule-answer chosen s)) chosen
                                      (format "condition ~a, so ~a" (if c "holds" "fails") chosen))])]
        [(most-detailed-group-first)
         (define per (for/list ([g groups]) (cons g (sit pg options now item g))))
         (define vs (for/list ([x per]) (verdict (format "side-with-the-group: ~a" (hash-ref (car x) 'name)) (cdr x) 'side-with-the-group)))
         (define levels (sort (remove-duplicates (map (lambda (g) (length (hash-ref g 'by))) groups)) >))
         (define-values (answer note)
           (let loop ([ls levels])
             (cond [(null? ls) (values #f "no group has a clear majority")]
                   [else (define here (for*/list ([x per] #:when (= (length (hash-ref (car x) 'by)) (car ls))
                                                  [a (in-value (single (rule-answer 'side-with-the-group (cdr x))))] #:when a)
                                        (cons (hash-ref (car x) 'name) a)))
                         (define distinct (remove-duplicates (map cdr here)))
                         (cond [(null? here) (loop (cdr ls))]
                               [(= 1 (length distinct)) (values (car distinct) "the most detailed groups with a clear majority agree")]
                               [else (values #f (format "conflict: ~a" (string-join (for/list ([x here]) (format "~a says ~a" (car x) (cdr x))) "; ")))])])))
         (decision-result label options vs answer (and answer "side-with-the-group") note)])))
  (define out (hasheq 'status "ok" 'grammar "search-v0.4" 'mode "predict" 'kind (~a (program-name pg)) 'decisions decisions))
  (if replay
      (hash-set* out 'replay (for/list ([x replay]) (hasheq 'rule (~a (car x)) 'replayed (cdr x) 'of (add1 (- (list-ref policy 4) (list-ref policy 2)))))
                 'chosen_rule (~a (car (argmax cdr replay))))
      out))

;; ---------- searching

(define (dependencies lib readings expr)
  (define words (make-hash)) (define group? (box #f)) (define seen (make-hash))
  (let walk ([e expr])
    (cond [(eq? e 'the-group) (set-box! group? #t)]
          [(pair? e)
           (cond [(and (eq? (car e) 'applies) (pair? (cdr e)))
                  (define w (cadr e))
                  (hash-set! words w #t)
                  (unless (hash-ref seen (cons 'm w) #f)
                    (hash-set! seen (cons 'm w) #t)
                    (define m (hash-ref (library-meanings lib) w #f))
                    (define alts (hash-ref readings w (lambda () (if m (list (list (car (hash-ref m 'readings)) '())) '()))))
                    (for ([a alts]) (walk (hash-ref (car a) 'body))))
                  (for-each walk (cddr e))]
                 [(and (eq? (car e) 'result-of) (pair? (cdr e)))
                  (unless (hash-ref seen (cons 'r (cadr e)) #f)
                    (hash-set! seen (cons 'r (cadr e)) #t)
                    (define r (hash-ref (library-rules lib) (cadr e)))
                    (walk (hash-ref r 'answer)) (for-each walk (hash-ref r 'needs)))]
                 [(hash-has-key? (library-measures lib) (car e))
                  (unless (hash-ref seen (cons 'x (car e)) #f)
                    (hash-set! seen (cons 'x (car e)) #t)
                    (walk (cdr (hash-ref (library-measures lib) (car e)))))
                  (for-each walk (cdr e))]
                 [else (for-each walk e)])]
          [else (void)]))
  (values (sort (hash-keys words) symbol<?) (unbox group?)))

(define (reading-choices pg words)
  (define lib (program-lib pg))
  (let loop ([ws words])
    (if (null? ws)
        (list (cons (hash) '()))
        (let* ([w (car ws)]
               [m (hash-ref (library-meanings lib) w)]
               [alts (hash-ref (program-readings pg) w (lambda () (list (list (car (hash-ref m 'readings)) '()))))])
          (for*/list ([rest (loop (cdr ws))] [k (in-range (length alts))])
            (define sel (list-ref alts k))
            (cons (hash-set (car rest) w k)
                  (cons (hasheq 'word (~a w) 'reading (~a (hash-ref (car sel) 'name)) 'given (map ~a (cadr sel))
                                'source (hash-ref (car sel) 'source) 'position (add1 k) 'of (length alts))
                        (cdr rest))))))))

(define (chosen-readings pg choice)
  (for/hash ([(w k) choice] #:when (hash-has-key? (program-readings pg) w)) (values w (list (list-ref (hash-ref (program-readings pg) w) k)))))

(define (candidates pg options now item)
  (define lib (program-lib pg))
  (define groups (let ([gs (program-groups pg)])
                   (sort (filter (lambda (g) (or (not (hash-ref g 'about)) (equal? (hash-ref g 'about) item))) gs)
                         > #:key (lambda (g) (length (hash-ref g 'by))))))
  (define cs
    (for*/list ([r (program-tried pg)]
                [i (in-value (index-of (program-tried pg) r))]
                [body (in-value (let ([x (hash-ref (library-rules lib) r)]) (list (hash-ref x 'answer) (hash-ref x 'needs))))]
                [rchoice (in-list (reading-choices pg (let-values ([(ws g?) (dependencies lib (program-readings pg) body)]) ws)))]
                ;; does this rule, under these readings, use the group? only then is each group a separate candidate
                [uses-group? (in-value (let-values ([(ws g?) (dependencies lib (chosen-readings pg (car rchoice)) body)]) g?))]
                [gchoice (in-list (if (and uses-group? (> (length groups) 1)) (for/list ([g groups] [k (in-naturals)]) (cons g k)) (list (cons 'default 0))))])
      (define s (sit pg options now item (car gchoice) (car rchoice)))
      (define a (rule-answer r s))
      (define gname (cond [(not (eq? (car gchoice) 'default)) (hash-ref (car gchoice) 'name)]
                          [(and uses-group? (situation-group s)) (hash-ref (situation-group s) 'name)]
                          [else #f]))
      (hasheq 'rule (~a r) 'rule_source (hash-ref (hash-ref (library-rules lib) r) 'source)
              'group (or gname (json-null))
              'readings (cdr rchoice)
              'label (string-join (append (list (~a r))
                                          (if gname (list (format "group: ~a" gname)) '())
                                          (for/list ([d (cdr rchoice)] #:when (> (hash-ref d 'of) 1)) (format "~a read as ~a" (hash-ref d 'word) (hash-ref d 'reading))))
                                  "; ")
              'answer (if (single a) (~a a) (json-null))
              'status (status a s r)
              'trace (hash-ref (situation-cache s) (cons 'trace r) '())
              'uses (hash-ref (situation-cache s) (cons 'uses r) '())
              'specificity (+ (cdr gchoice) (for/sum ([d (cdr rchoice)]) (sub1 (hash-ref d 'position))))
              'order i)))
  (sort cs (lambda (a b) (or (< (hash-ref a 'specificity) (hash-ref b 'specificity))
                             (and (= (hash-ref a 'specificity) (hash-ref b 'specificity)) (< (hash-ref a 'order) (hash-ref b 'order)))))))

(define (candidate->verdict c)
  (hasheq 'rule (hash-ref c 'label) 'answer (hash-ref c 'answer) 'trace (hash-ref c 'trace) 'uses (hash-ref c 'uses)
          'status (hash-ref c 'status) 'source (hash-ref c 'rule_source) 'why (hash-ref c 'status)))

(define (explain pg observed)
  (define points (program-points pg))
  (unless (= (length observed) (length points))
    (fail "(observed ...) needs ~a answer(s), one per predicted decision; got ~a" (length points) (length observed)))
  (define predicted (hash-ref (predict pg) 'decisions))
  (hasheq 'status "ok" 'grammar "search-v0.4" 'mode "explain" 'kind (~a (program-name pg))
          'decisions
          (for/list ([pt points] [obs observed] [pd predicted])
            (define-values (label options now item) (apply values pt))
            (define want (~a obs))
            (unless (member want (map ~a options)) (fail "observed ~a is not one of the options for ~a" want label))
            (define by (hash-ref pd 'answered_by))
            (define cs (for/list ([c (candidates pg options now item)])
                         (hash-set c 'role (if (and (string? by) (string-prefix? (hash-ref c 'label) by)) "the prediction's rule" "alternative hypothesis"))))
            (define paths (filter (lambda (c) (equal? (hash-ref c 'answer) want)) cs))
            (define unresolved (filter (lambda (c) (string-prefix? (hash-ref c 'status) "unknown")) cs))
            (define reachable (remove-duplicates (filter string? (map (lambda (c) (hash-ref c 'answer)) cs))))
            (hasheq 'label label 'observed want 'options (map ~a options) 'candidates cs
                    'paths (map (lambda (c) (hash-ref c 'label)) paths) 'reachable reachable
                    'outcome (cond [(pair? paths) "explained"] [(pair? unresolved) "unresolved"] [else "no path"])
                    'verdict
                    (cond [(pair? paths) (format "explained: ~a of ~a candidates reach ~a; first in search order: ~a (~a)"
                                                 (length paths) (length cs) want (hash-ref (car paths) 'label) (hash-ref (car paths) 'role))]
                          [(pair? unresolved)
                           (format "unresolved: no evaluated candidate reaches ~a; ~a of ~a candidates could not be evaluated (~a)"
                                   want (length unresolved) (length cs)
                                   (string-join (remove-duplicates (map (lambda (c) (hash-ref c 'status)) unresolved)) "; "))]
                          [else (format "no path: all ~a candidates were evaluated and none reaches ~a; they give ~a"
                                        (length cs) want (if (null? reachable) "no single answer" (string-join reachable ", ")))])))))

;; ------------------------------------------------------------------ top level

(define (run-forms forms)
  (when (null? forms) (fail "no program given"))
  (define target (last forms))
  (define programs (for/hash ([f forms] #:when (and (pair? f) (eq? (car f) 'decision))) (values (cadr f) f)))
  (cond [(and (pair? target) (eq? (car target) 'decision)) (predict (parse-program target))]
        [(and (pair? target) (eq? (car target) 'explain))
         (unless (and (= (length target) 3) (pair? (caddr target)) (eq? (car (caddr target)) 'observed))
           (fail "expected (explain NAME (observed ANSWER ...))"))
         (define p (hash-ref programs (cadr target) (lambda () (fail "no program named ~a to explain" (cadr target)))))
         (explain (parse-program p) (cdr (caddr target)))]
        [else (fail "expected (decision ...) or (explain ...)")]))
