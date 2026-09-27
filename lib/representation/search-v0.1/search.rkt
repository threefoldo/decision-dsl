#lang racket/base
;; Decision search DSL, grammar v0.1 (see GRAMMAR.md).
;; A program describes a decision: options, what is known, rules to try, how to answer, and what to predict.
;; Rules, measures and meanings are written in a library file (library/*.dsl), never in this interpreter.
;; Every clause, operation, rule and policy is checked; anything unknown rejects the program.

(require json racket/list racket/string racket/format racket/runtime-path)
(provide run-program)
(define-runtime-path here ".")
(define (fail fmt . args) (raise-user-error 'program (apply format fmt args)))

;; trace: what a rule computed on the way to its answer (scores compared, values named)
(define current-trace (make-parameter #f))
(define (note! fmt . args) (let ([t (current-trace)]) (when t (set-box! t (append (unbox t) (list (apply format fmt args)))))))
(define (show v)
  (cond [(and (real? v) (integer? v)) (~a (inexact->exact v))]
        [(and (rational? v) (exact? v)) (~r v #:precision 1)]
        [(real? v) (~r v #:precision 3)]
        [(hash? v) (string-append "(" (string-join (for/list ([k (sort (hash-keys v) (lambda (a b) (string<? (~a a) (~a b))))])
                                                     (format "~a ~a" k (show (hash-ref v k)))) ", ") ")")]
        [else (~a v)]))

(define (clauses form head) (filter (lambda (c) (and (pair? c) (eq? (car c) head))) form))
(define (one form head) (let ([c (clauses form head)]) (if (null? c) #f (car c))))
(define (need form head) (or (one form head) (fail "missing (~a ...)" head)))

;; ------------------------------------------------------------------ library

(struct library (measures meanings rules))
(define (load-library name)
  (define path (build-path here "library" (format "~a.dsl" name)))
  (unless (file-exists? path) (fail "no library named ~a" name))
  (define form (call-with-input-file path read))
  (for ([c (cddr form)]) (unless (and (pair? c) (memq (car c) '(measure meaning rule))) (fail "unknown library form: ~s" c)))
  (define (defs head) (for/hash ([d (clauses form head)]) (values (car (cadr d)) (cons (cdr (cadr d)) (caddr d)))))
  (library (defs 'measure) (defs 'meaning)
           (for/hash ([r (clauses form 'rule)])
             (values (cadr r) (hasheq 'says (cadr (need r 'says)) 'needs (let ([n (one r 'needs)]) (if n (cdr n) '()))
                                      'answer (cadr (need r 'answer)))))))

;; ------------------------------------------------------------------ what one decision sees

(struct situation (options scale person population things groups group checks events now item readings lib [cache #:mutable]))

(define (record fields) (for/hash ([f fields]) (values (car f) (if (= 2 (length f)) (cadr f) (cdr f)))))

(define (group-record g)
  (define picks (clauses (cddr g) 'picked))
  (define total (for/sum ([x picks]) (caddr x)))
  (hasheq 'name (cadr g)
          'by (let ([b (one (cddr g) 'by)]) (if b (cdr b) '()))
          'about (let ([a (one (cddr g) 'about)]) (and a (cadr a)))
          'people (if (pair? picks) total (let ([p (one (cddr g) 'people)]) (if p (cadr p) 0)))
          'shares (if (pair? picks)
                      (for/hash ([x picks]) (values (cadr x) (/ (caddr x) total)))
                      (for/hash ([x (clauses (cddr g) 'share)]) (values (cadr x) (caddr x))))))

;; ------------------------------------------------------------------ operations

(define (ev e env s)
  (define (go x) (ev x env s))
  (cond
    [(or (number? e) (string? e) (boolean? e)) e]
    [(symbol? e)
     (cond [(hash-has-key? env e) (hash-ref env e)]
           [(eq? e 'no-answer) #f]
           [(eq? e 'the-group) (situation-group s)]
           [(eq? e 'the-scale) (situation-scale s)]
           [(eq? e 'person) (situation-person s)]
           [(eq? e 'population) (situation-population s)]
           [(eq? e 'item) (situation-item s)]
           [else e])]                                     ; a plain name: better, opposite-of, a deck, a feature
    [(not (pair? e)) (fail "cannot read ~s" e)]
    [else
     (define h (car e))
     (define args (cdr e))
     (case h
       ;; access
       [(the)
        (cond [(and (= (length args) 5) (eq? (car args) 'share) (eq? (cadr args) 'of) (eq? (list-ref args 3) 'in))
               (let ([g (go (list-ref args 4))]) (and g (hash-ref (hash-ref g 'shares) (go (caddr args)) 0)))]
              [(and (= (length args) 3) (eq? (cadr args) 'of)) (field (go* (car args) env) (go (caddr args)) s)]
              [(and (pair? args) (eq? (car args) 'option)) (choose-option args env s)]
              [else (fail "unknown form (the ~s ...)" (car args))])]
       [(options) (cond [(null? args) (situation-options s)]
                        [(eq? (car args) 'except) (remove (go (cadr args)) (situation-options s))]
                        [else (fail "expected (options) or (options except X)")])]
       [(option) (list-ref (situation-options s) (sub1 (go (cadr args))))]            ; (option number N)
       [(last) (last (situation-options s))]                                          ; (last option)
       [(earlier) (situation-events s)]                                               ; (earlier events)
       [(latest) (let ([l (go (car args))]) (and (pair? l) (last l)))]
       [(fields) (let ([x (go (cadr args))]) (let ([r (as-record x s)]) (if r (sort (hash-keys r) symbol<?) '())))]
       [(all) (case (car args)
                [(check) (situation-checks s)]
                [(group) (situation-groups s)]
                [else (fail "unknown collection (all ~a)" (car args))])]
       [(largest) (let ([g (go (caddr args))]) (and g (apply max 0 (hash-values (hash-ref g 'shares)))))] ; (largest share in G)
       ;; comparing and calculating
       [(is) (equal? (go (car args)) (go (cadr args)))]
       [(more-than less-than at-least at-most)
        (let ([a (go (car args))] [b (go (cadr args))])
          (and (real? a) (real? b) ((case h [(more-than) >] [(less-than) <] [(at-least) >=] [(at-most) <=]) a b)))]
       [(minus plus times distance)
        (let ([a (go (car args))] [b (go (cadr args))])
          (and (real? a) (real? b) (case h [(minus) (- a b)] [(plus) (+ a b)] [(times) (* a b)] [(distance) (abs (- a b))])))]
       [(both) (and (go (car args)) (go (cadr args)) #t)]
       [(either) (and (or (go (car args)) (go (cadr args))) #t)]
       [(not) (not (go (car args)))]
       ;; collections
       [(those count any none)
        (check-shape e '(_ in _ where _))
        (define kept (filter (lambda (x) (ev (list-ref args 4) (hash-set env (car args) x) s)) (go (caddr args))))
        (case h [(those) kept] [(count) (length kept)] [(any) (pair? kept)] [(none) (null? kept)])]
       [(total average)
        (check-shape e '(_ for _ in _))
        (define vals (for/list ([x (go (list-ref args 4))]) (ev (car args) (hash-set env (caddr args) x) s)))
        (cond [(ormap not vals) #f]
              [(eq? h 'total) (apply + vals)]
              [(null? vals) #f]
              [else (/ (apply + vals) (length vals))])]
       ;; ordered scales and meaning relations
       [(position-of) (index-of (go (caddr args)) (go (car args)))]
       [(one-step) (let* ([os (situation-options s)] [x (go (cadr args))] [i (index-of os x)])
                     (and i (list-ref os (max 0 (min (sub1 (length os)) ((if (eq? (car args) 'earlier-than) sub1 add1) i))))))]
       [(mirror) (let ([r (go (car args))] [sc (go (caddr args))]) (and (real? r) (- (+ (apply min sc) (apply max sc)) r)))]
       ;; conditions and naming
       [(if) (if (go (car args)) (go (cadr args)) (go (caddr args)))]
       [(cond) (let loop ([cs args])
                 (cond [(null? cs) #f]
                       [(eq? (caar cs) 'otherwise) (go (cadar cs))]
                       [(go (caar cs)) (go (cadar cs))]
                       [else (loop (cdr cs))]))]
       [(with) (let ([v (go (cadr (car args)))])
                 (unless (pair? v) (note! "~a = ~a" (car (car args)) (show v)))
                 (ev (cadr args) (hash-set env (car (car args)) v) s))]
       ;; composition
       [(result-of) (rule-answer (car args) s)]
       [(applies) (call-definition (car args) (map go (cdr args)) s #t)]
       [else
        (define lib (situation-lib s))
        (cond [(or (hash-has-key? (library-measures lib) h) (hash-has-key? (library-meanings lib) h))
               (call-definition h (map go args) s #f)]
              [else (fail "unknown operation: ~a" h)])])]))

(define (go* x env) (if (and (symbol? x) (hash-has-key? env x)) (hash-ref env x) x))   ; a field name may be a variable

(define (as-record x s)
  (cond [(hash? x) x]
        [(or (symbol? x) (string? x)) (hash-ref (situation-things s) x #f)]
        [else #f]))

(define (field f x s)
  (define r (as-record x s))
  (and r (hash-ref r f #f)))

(define (check-shape e shape)
  (unless (and (= (length (cdr e)) (length shape)) (for/and ([x (cdr e)] [p shape]) (or (eq? p '_) (eq? x p))))
    (fail "expected ~s, got ~s" (cons (car e) shape) e)))

(define (call-definition name vals s reading?)
  (define lib (situation-lib s))
  (define def (or (and reading? (hash-ref (situation-readings s) name #f))
                  (hash-ref (library-measures lib) name #f)
                  (hash-ref (library-meanings lib) name #f)
                  (fail "unknown measure or meaning: ~a" name)))
  (unless (= (length (car def)) (length vals)) (fail "~a takes ~a value(s)" name (length (car def))))
  (ev (cdr def) (for/hash ([p (car def)] [v vals]) (values p v)) s))

;; (the option with the most|least SCORE [among L] [otherwise-among L] [breaking ties by listed order])
(define (choose-option args env s)
  (unless (and (>= (length args) 5) (eq? (list-ref args 1) 'with) (eq? (list-ref args 2) 'the) (memq (list-ref args 3) '(most least)))
    (fail "expected (the option with the most|least SCORE ...)"))
  (define most? (eq? (list-ref args 3) 'most))
  (define score (list-ref args 4))
  (define rest (list-tail args 5))
  (for ([w rest]) (unless (or (pair? w) (memq w '(among otherwise-among breaking ties by listed order)))
                    (fail "unknown word in (the option with ...): ~a" w)))
  (define (opt key) (let ([m (memq key rest)]) (and m (cadr m))))
  (define by-order? (and (memq 'breaking rest) #t))
  (define (scored cands) (for*/list ([o cands] [v (in-value (ev score (hash-set env 'option o) s))] #:when (real? v)) (cons o v)))
  (define first-list (if (opt 'among) (ev (opt 'among) env s) (situation-options s)))
  (define pairs (let ([p (scored first-list)])
                  (if (and (null? p) (opt 'otherwise-among)) (scored (ev (opt 'otherwise-among) env s)) p)))
  (note! "~a: ~a" (if most? "most" "least")
         (if (null? pairs) "nothing to compare" (string-join (for/list ([p pairs]) (format "~a ~a" (car p) (show (cdr p)))) ", ")))
  (cond [(null? pairs) (if (and by-order? (pair? first-list)) (car first-list) #f)]
        [else (define best (apply (if most? max min) (map cdr pairs)))
              (define top (for/list ([p pairs] #:when (= (cdr p) best)) (car p)))
              (cond [(= 1 (length top)) (car top)] [by-order? (car top)] [else (cons 'tie top)])]))

(define (applicable? r s) (for/and ([n (hash-ref r 'needs)]) (and (ev n (hash) s) #t)))

(define (rule-answer name s)
  (define cache (situation-cache s))
  (cond [(hash-has-key? cache name) (hash-ref cache name)]
        [else (define r (or (hash-ref (library-rules (situation-lib s)) name #f) (fail "unknown rule: ~a" name)))
              (define t (box '()))
              (define a (parameterize ([current-trace t]) (and (applicable? r s) (ev (hash-ref r 'answer) (hash) s))))
              (set-situation-cache! s (hash-set (hash-set cache name a) (cons 'trace name) (unbox t)))
              (note! "~a gives ~a" name (if (single a) (show a) "no single answer"))
              a]))

(define (single a) (and a (not (pair? a)) a))

(define (verdict label s name)
  (define r (hash-ref (library-rules (situation-lib s)) name))
  (define a (rule-answer name s))
  (hasheq 'rule label 'answer (if (single a) (~a a) (json-null))
          'trace (hash-ref (situation-cache s) (cons 'trace name) '())
          'why (string-append (hash-ref r 'says)
                              (cond [(not (applicable? r s)) " (Not applicable here.)"]
                                    [(pair? a) (format " Tie between ~a." (string-join (map ~a (cdr a)) " and "))]
                                    [(not a) " (No answer.)"]
                                    [else ""]))
          'uses '()))

(define (decision-result label options verdicts answer by note)
  (hasheq 'label label 'options (map ~a options) 'rules verdicts 'answer (if answer (~a answer) (json-null))
          'answered_by (if by (~a by) (json-null)) 'note note))

;; ------------------------------------------------------------------ programs

(define CLAUSES '(uses asks options person thing group population events check reads try answer-with predict))
(define POLICIES '(first-rule-that-answers agreeing-rules the-rule-that-best-replays most-detailed-group-first if))

(define (run-program p)
  (unless (and (pair? p) (eq? (car p) 'decision) (symbol? (cadr p))) (fail "a program starts with (decision NAME ...)"))
  (for ([c (cddr p)]) (unless (and (pair? c) (memq (car c) CLAUSES)) (fail "unknown clause: ~s" (if (pair? c) (car c) c))))
  (define lib (load-library (cadr (need p 'uses))))
  (define tried (cdr (need p 'try)))
  (for ([r tried]) (unless (hash-has-key? (library-rules lib) r) (fail "rule not in the library: ~a" r)))
  (define policy (cadr (need p 'answer-with)))
  (unless (and (pair? policy) (memq (car policy) POLICIES)) (fail "unknown answer policy: ~s" policy))
  (define readings
    (for/hash ([r (clauses p 'reads)])
      (unless (and (= (length r) 4) (pair? (cadr r)) (eq? (caddr r) 'as)) (fail "expected (reads (WORD ARGS ...) as EXPRESSION)"))
      (unless (hash-has-key? (library-meanings lib) (car (cadr r))) (fail "~a is not a meaning in the library" (car (cadr r))))
      (values (car (cadr r)) (cons (cdr (cadr r)) (cadddr r)))))
  ;; what the program knows
  (define oc (one p 'options))
  (define scale? (and oc (pair? (cdr oc)) (eq? (cadr oc) 'on-scale)))
  (define scale (if scale? (map car (cddr oc)) '()))
  (define declared-options (cond [(not oc) #f] [scale? scale] [else (cdr oc)]))
  (define person (record (let ([x (one p 'person)]) (if x (cdr x) '()))))
  (define population (record (let ([x (one p 'population)]) (if x (cdr x) '()))))
  (define things (for/hash ([t (clauses p 'thing)]) (values (cadr t) (record (cddr t)))))
  (define groups (map group-record (clauses p 'group)))
  (define checks (for/list ([c (clauses p 'check)]) (hasheq 'first (cadr c) 'relation (caddr c) 'second (cadddr c))))
  (define ev-clause (one p 'events))
  (define-values (events order-field choice-field)
    (if ev-clause
        (let* ([x (cdr ev-clause)] [get (lambda (k) (let ([m (memq k x)]) (and m (cadr m))))])
          (unless (and (get 'from) (get 'under) (get 'ordered-by) (get 'choice-in))
            (fail "expected (events from FILE under KEY ordered-by FIELD choice-in FIELD)"))
          (define data (hash-ref (call-with-input-file (get 'from) read-json) (get 'under)))
          (values (for/list ([t data]) (for/hasheq ([(k v) t]) (values k (if (and (eq? k (get 'choice-in)) (string? v)) (string->symbol v) v))))
                  (get 'ordered-by) (get 'choice-in)))
        (values '() #f #f)))
  (define (sit options now item)
    (define group (or (for/first ([g groups] #:when (and item (equal? (hash-ref g 'about) item))) g)
                      (for/first ([g groups] #:unless (hash-ref g 'about)) g)))
    (situation options scale person population things groups group checks
               (if now (filter (lambda (t) (< (hash-ref t order-field) now)) events) events)
               now item readings lib (hash)))
  (define (verdicts s) (for/list ([r tried]) (verdict (~a r) s r)))
  ;; the decisions to predict
  (define pr (cdr (need p 'predict)))
  (define points
    (cond [(equal? pr '(once)) (list (list "the choice" declared-options #f #f))]
          [(and (pair? (car pr)) (eq? (caar pr) 'each) (eq? (cadar pr) 'trial))
           (define x (car pr))                                          ; (each trial from A to B)
           (for/list ([t (in-range (list-ref x 3) (add1 (list-ref x 5)))]) (list (format "trial ~a" t) declared-options t #f))]
          [(and (pair? (car pr)) (eq? (caar pr) 'each) (eq? (cadar pr) 'item))
           (for/list ([it (cdddr (car pr))] [i (in-naturals 1)])      ; (each item in V ...)
             (if (pair? it)
                 (list (string-join (map ~a it) ", ") it #f #f)
                 (list (~a it) declared-options #f it)))]
          [else (fail "expected (predict once), (predict (each trial from A to B)) or (predict (each item in ...))")]))
  (for ([pt points]) (unless (second pt) (fail "no options for ~a" (first pt))))
  (define (first-answer vs)
    (or (for/first ([v vs] #:when (string? (hash-ref v 'answer))) (cons (hash-ref v 'answer) (hash-ref v 'rule))) (cons #f #f)))
  (define replay
    (and (eq? (car policy) 'the-rule-that-best-replays)
         (let ([a (list-ref policy 2)] [b (list-ref policy 4)])
           (unless events (fail "the-rule-that-best-replays needs (events ...)"))
           (for/list ([r tried])
             (cons r (for/sum ([t (in-range a (add1 b))])
                       (define actual (for/first ([e events] #:when (= (hash-ref e order-field) t)) (hash-ref e choice-field)))
                       (if (equal? (single (rule-answer r (sit declared-options t #f))) actual) 1 0)))))))
  (define decisions
    (for/list ([pt points])
      (define-values (label options now item) (apply values pt))
      (define s (sit options now item))
      (case (car policy)
        [(first-rule-that-answers)
         (define vs (verdicts s)) (define fa (first-answer vs))
         (decision-result label options vs (car fa) (cdr fa) "answer: the first rule, in the order tried, that gives a single answer")]
        [(agreeing-rules)
         (define vs (verdicts s))
         (define answers (remove-duplicates (filter string? (map (lambda (v) (hash-ref v 'answer)) vs))))
         (decision-result label options vs (and (= 1 (length answers)) (car answers)) (and (= 1 (length answers)) "agreeing-rules")
                          (if (> (length answers) 1) (format "conflict: the rules give ~a" (string-join answers ", ")) "answer: what every answering rule agrees on"))]
        [(the-rule-that-best-replays)
         (define chosen (car (argmax cdr replay)))
         (decision-result label options (verdicts s) (single (rule-answer chosen s)) chosen
                          (format "answer: ~a, the rule that best replayed trials ~a-~a" chosen (list-ref policy 2) (list-ref policy 4)))]
        [(if)
         (define chosen (if (ev (cadr policy) (hash) s) (caddr policy) (cadddr policy)))
         (decision-result label options (verdicts s) (single (rule-answer chosen s)) chosen
                          (format "condition ~a, so ~a" (if (ev (cadr policy) (hash) s) "holds" "fails") chosen))]
        [(most-detailed-group-first)
         (define per (for/list ([g groups]) (cons g (struct-copy situation s [group g] [cache (hash)]))))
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
                               [(= 1 (length distinct)) (values (car distinct) (format "the most detailed groups with a clear majority agree"))]
                               [else (values #f (format "conflict: ~a" (string-join (for/list ([x here]) (format "~a says ~a" (car x) (cdr x))) "; ")))])])))
         (decision-result label options vs answer (and answer "most-detailed-group-first") note)])))
  (define out (hasheq 'status "ok" 'grammar "search-v0.1" 'kind (~a (cadr p)) 'question (let ([a (one p 'asks)]) (if a (cadr a) ""))
                      'decisions decisions))
  (if replay
      (hash-set* out 'replay (for/list ([x replay]) (hasheq 'rule (~a (car x)) 'replayed (cdr x) 'of (add1 (- (list-ref policy 4) (list-ref policy 2)))))
                 'chosen_rule (~a (car (argmax cdr replay))))
      out))
