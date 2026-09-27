#lang racket/base
;; General interpreter for batch-01 programs whose rules are written in the DSL (library/*.dsl).
;; No rule, measure or meaning is implemented here: this file only knows the operations listed in
;; RULES-IN-DSL.md, how to set up the decisions a program asks for, and how answer policies combine rules.
;; Every form it does not know rejects the program.
;;
;; Usage: racket rule-dsl.rkt < program.dsl        (prints JSON, in the same shape as batch-dsl.rkt)

(require json racket/list racket/string racket/format racket/runtime-path)
(define-runtime-path here ".")
(define (fail fmt . args) (raise-user-error 'program (apply format fmt args)))

(define (clauses form head) (filter (lambda (c) (and (pair? c) (eq? (car c) head))) form))
(define (one form head) (let ([c (clauses form head)]) (if (null? c) #f (car c))))
(define (need form head) (or (one form head) (fail "missing (~a ...)" head)))

;; ------------------------------------------------------------------ library

(struct library (measures meanings rules))          ; name -> (cons params body); rules: name -> hash
(define (load-library name)
  (define form (call-with-input-file (build-path here "library" (format "~a.dsl" name)) read))
  (define (defs head) (for/hash ([d (clauses form head)]) (values (car (cadr d)) (cons (cdr (cadr d)) (caddr d)))))
  (library (defs 'measure) (defs 'meaning)
           (for/hash ([r (clauses form 'rule)])
             (values (cadr r) (hasheq 'says (cadr (need r 'says)) 'needs (let ([n (one r 'needs)]) (if n (cdr n) '()))
                                      'answer (cadr (need r 'answer)))))))

;; ------------------------------------------------------------------ the situation one decision sees

(struct situation (options facts objects ratings relations checks scale group population history statement
                   readings lib [cache #:mutable]))

(define (group-record g)
  (define picks (clauses (cddr g) 'picked))
  (define shares (clauses (cddr g) 'share))
  (define people (let ([p (one (cddr g) 'people)]) (and p (cadr p))))
  (cond [(pair? picks)
         (define total (for/sum ([x picks]) (caddr x)))
         (hasheq 'name (cadr g) 'by '() 'people total 'shares (for/hash ([x picks]) (values (cadr x) (/ (caddr x) total))))]
        [else (hasheq 'name (cadr g) 'by (let ([b (one (cddr g) 'by)]) (if b (cdr b) '())) 'people (or people 0)
                      'shares (for/hash ([x shares]) (values (cadr x) (caddr x))))]))

;; ------------------------------------------------------------------ operations

(define (ev e env s)
  (define (go x) (ev x env s))
  (define (bind var val) (hash-set env var val))
  (cond
    [(or (number? e) (string? e) (boolean? e)) e]
    [(symbol? e)
     (cond [(hash-has-key? env e) (hash-ref env e)]
           [(eq? e 'no-answer) #f]
           [(eq? e 'the-group) (situation-group s)]
           [(eq? e 'the-scale) (situation-scale s)]
           [(eq? e 'statement) (situation-statement s)]
           [else e])]                                          ; a name such as better, opposite-of or a deck
    [(not (pair? e)) (fail "cannot read ~s" e)]
    [else
     (define h (car e))
     (define args (cdr e))
     (case h
       ;; access
       [(the) (cond [(and (= (length args) 3) (eq? (cadr args) 'of))
                     (field-of (let ([f (car args)]) (if (hash-has-key? env f) (hash-ref env f) f)) (go (caddr args)) s)]
                    [(and (pair? args) (eq? (car args) 'option)) (choose-option args env s)]
                    [else (fail "unknown form (the ~s ...)" (car args))])]
       [(fact) (hash-ref (situation-facts s) (car args) #f)]
       [(population) (let ([v (hash-ref (situation-population s) (car args) #f)]) (and v (if (= 1 (length v)) (car v) v)))]
       [(share-of) (let ([g (go (caddr args))]) (and g (hash-ref (hash-ref g 'shares) (go (car args)) 0)))]
       [(people-in) (let ([g (go (car args))]) (and g (hash-ref g 'people)))]
       [(largest-share) (let ([g (go (cadr args))]) (and g (apply max 0 (hash-values (hash-ref g 'shares)))))]
       [(earlier-trials) (situation-history s)]
       [(last-trial) (let ([h (situation-history s)]) (and (pair? h) (last h)))]
       [(options) (situation-options s)]
       [(other-options) (let ([x (go (car args))]) (remove x (situation-options s)))]
       [(tried-options) (filter (lambda (o) (for/or ([t (situation-history s)]) (equal? (hash-ref t 'deck) o))) (situation-options s))]
       [(option-number) (list-ref (situation-options s) (sub1 (go (car args))))]
       [(last-option) (last (situation-options s))]
       [(features) (remove-duplicates (append* (map hash-keys (hash-values (situation-objects s)))))]
       [(rating-of) (hash-ref (situation-ratings s) (go (car args)) #f)]
       [(relation-of) (let ([r (hash-ref (situation-relations s) (go (car args)) #f)]) (and r (car r)))]
       [(partner-of) (let ([r (hash-ref (situation-relations s) (go (car args)) #f)]) (and r (cdr r)))]
       [(checks) (situation-checks s)]
       [(first-of) (car (go (car args)))]
       [(second-of) (caddr (go (car args)))]
       ;; comparing and calculating
       [(is) (equal? (go (car args)) (go (cadr args)))]
       [(more-than less-than at-least at-most)
        (let ([a (go (car args))] [b (go (cadr args))])
          (and (real? a) (real? b) ((case h [(more-than) >] [(less-than) <] [(at-least) >=] [(at-most) <=]) a b)))]
       [(minus plus times distance)
        (let ([a (go (car args))] [b (go (cadr args))])
          (and (real? a) (real? b) (case h [(minus) (- a b)] [(plus) (+ a b)] [(times) (* a b)] [(distance) (abs (- a b))])))]
       [(both) (and (go (car args)) (go (cadr args)) #t)]
       [(either) (or (go (car args)) (go (cadr args)))]
       [(not) (not (go (car args)))]
       ;; collections: (those v in L where C) (count v in L where C) (any/none v in L where C)
       ;;              (total E for v in L) (average E for v in L)
       [(those count any none)
        (check-shape e '(_ in _ where _))
        (define var (car args))
        (define kept (filter (lambda (x) (ev (list-ref args 4) (bind var x) s)) (go (caddr args))))
        (case h [(those) kept] [(count) (length kept)] [(any) (pair? kept)] [(none) (null? kept)])]
       [(total average)
        (check-shape e '(_ for _ in _))
        (define vals (for/list ([x (go (list-ref args 4))]) (ev (car args) (bind (caddr args) x) s)))
        (cond [(ormap not vals) #f]
              [(eq? h 'total) (apply + vals)]
              [(null? vals) #f]
              [else (/ (apply + vals) (length vals))])]
       ;; ordered scales and meaning relations
       [(position-of) (index-of (go (caddr args)) (go (car args)))]
       [(one-step) (let* ([os (situation-options s)] [x (go (cadr args))] [i (index-of os x)])
                     (and i (list-ref os (max 0 (min (sub1 (length os)) ((if (eq? (car args) 'earlier-than) sub1 add1) i))))))]
       [(mirror) (let ([r (go (car args))] [sc (go (caddr args))]) (and r (- (+ (apply min sc) (apply max sc)) r)))]
       ;; conditions and naming
       [(if) (if (go (car args)) (go (cadr args)) (go (caddr args)))]
       [(cond) (let loop ([cs args])
                 (cond [(null? cs) #f]
                       [(eq? (caar cs) 'otherwise) (go (cadar cs))]
                       [(go (caar cs)) (go (cadar cs))]
                       [else (loop (cdr cs))]))]
       [(with) (ev (cadr args) (bind (car (car args)) (go (cadr (car args)))) s)]
       ;; composition: another rule's answer; a vague word under this program's reading
       [(result-of) (rule-answer (car args) s)]
       [(applies) (call-definition (car args) (map go (cdr args)) s #t)]
       [else
        (cond [(or (hash-has-key? (library-measures (situation-lib s)) h) (hash-has-key? (library-meanings (situation-lib s)) h))
               (call-definition h (map go args) s #f)]
              [else (fail "unknown operation: ~a" h)])])]))

(define (check-shape e shape)
  (unless (and (= (length (cdr e)) (length shape))
               (for/and ([x (cdr e)] [p shape]) (or (eq? p '_) (eq? x p))))
    (fail "expected ~s, got ~s" (cons (car e) shape) e)))

(define (field-of f x s)
  (cond [(hash? x) (if (hash-has-key? x f) (hash-ref x f) (hash-ref (hash-ref (situation-objects s) x (hash)) f #f))]
        [(symbol? x) (hash-ref (hash-ref (situation-objects s) x (hash)) f #f)]
        [else #f]))

(define (call-definition name vals s reading?)
  (define lib (situation-lib s))
  (define def (or (and reading? (hash-ref (situation-readings s) name #f))
                  (hash-ref (library-measures lib) name #f)
                  (hash-ref (library-meanings lib) name #f)
                  (fail "unknown measure or meaning: ~a" name)))
  (unless (= (length (car def)) (length vals)) (fail "~a takes ~a value(s)" name (length (car def))))
  (ev (cdr def) (for/hash ([p (car def)] [v vals]) (values p v)) s))

;; (the option with the most|least SCORE [among L] [otherwise-among L2] [breaking ties by listed order])
(define (choose-option args env s)
  (unless (and (>= (length args) 5) (eq? (list-ref args 1) 'with) (eq? (list-ref args 2) 'the) (memq (list-ref args 3) '(most least)))
    (fail "expected (the option with the most|least SCORE ...)"))
  (define most? (eq? (list-ref args 3) 'most))
  (define score (list-ref args 4))
  (define rest (list-tail args 5))
  (define (opt key) (let ([m (memq key rest)]) (and m (cadr m))))
  (define by-order? (and (memq 'breaking rest) #t))
  (define (candidates l) (ev l env s))
  (define (scored cands)
    (for*/list ([o cands] [v (in-value (ev score (hash-set env 'option o) s))] #:when (real? v)) (cons o v)))
  (define first-list (if (opt 'among) (candidates (opt 'among)) (situation-options s)))
  (define pairs (let ([p (scored first-list)])
                  (if (and (null? p) (opt 'otherwise-among)) (scored (candidates (opt 'otherwise-among))) p)))
  (cond
    [(null? pairs) (if (and by-order? (pair? first-list)) (car first-list) #f)]
    [else
     (define best (apply (if most? max min) (map cdr pairs)))
     (define top (for/list ([p pairs] #:when (= (cdr p) best)) (car p)))
     (cond [(= 1 (length top)) (car top)]
           [by-order? (car top)]
           [else (cons 'tie top)])]))

(define (applicable? r s)
  (for/and ([n (hash-ref r 'needs)])
    (case n
      [(the-group) (and (situation-group s) #t)]
      [(earlier-trials) (pair? (situation-history s))]
      [(related-statement) (and (hash-ref (situation-relations s) (situation-statement s) #f) #t)]
      [else (and (hash-ref (situation-facts s) n #f) #t)])))

(define (rule-answer name s)
  (define cache (situation-cache s))
  (cond
    [(hash-has-key? cache name) (hash-ref cache name)]
    [else
     (define r (or (hash-ref (library-rules (situation-lib s)) name #f) (fail "unknown rule: ~a" name)))
     (define a (and (applicable? r s) (ev (hash-ref r 'answer) (hash) s)))
     (set-situation-cache! s (hash-set cache name a))
     a]))

;; ------------------------------------------------------------------ one verdict per rule

(define (verdict label s name)
  (define r (hash-ref (library-rules (situation-lib s)) name))
  (define a (rule-answer name s))
  (hasheq 'rule label
          'answer (if (or (not a) (pair? a)) (json-null) (~a a))
          'why (string-append (hash-ref r 'says)
                              (cond [(not (applicable? r s)) " (Not applicable here.)"]
                                    [(pair? a) (format " Tie between ~a." (string-join (map ~a (cdr a)) " and "))]
                                    [(not a) " (No answer.)"]
                                    [else ""]))
          'uses '()))

(define (decision-result label options verdicts answer by note)
  (hasheq 'label label 'options (map ~a options) 'rules verdicts
          'answer (if answer (~a answer) (json-null)) 'answered_by (if by (~a by) (json-null)) 'note note))

;; ------------------------------------------------------------------ programs

(define ALLOWED '(uses asks choose-from knows group population trial sample reads predict scale related check try answer-with))

(define (run p)
  (unless (and (pair? p) (eq? (car p) 'decision)) (fail "a program starts with (decision NAME ...)"))
  (for ([c (cddr p)])
    (unless (and (pair? c) (memq (car c) ALLOWED)) (fail "unknown clause: ~s" (if (pair? c) (car c) c))))
  (define lib (load-library (cadr (need p 'uses))))
  (define tried (cdr (need p 'try)))
  (for ([r tried]) (unless (hash-has-key? (library-rules lib) r) (fail "rule not in the library: ~a" r)))
  (define readings (for/hash ([r (clauses p 'reads)])
                     (unless (eq? (caddr r) 'as) (fail "expected (reads (WORD args) as EXPRESSION)"))
                     (values (car (cadr r)) (cons (cdr (cadr r)) (cadddr r)))))
  ;; what the program knows
  (define knows (clauses p 'knows))
  (define objects (for/hash ([k knows] #:when (symbol? (cadr k))) (values (cadr k) (for/hash ([f (cddr k)]) (values (car f) (cadr f))))))
  (define facts (for*/hash ([k knows] #:unless (symbol? (cadr k)) [f (cdr k)] #:unless (eq? (car f) 'rated)) (values (car f) (cadr f))))
  (define ratings (for*/hash ([k knows] #:unless (symbol? (cadr k)) [f (cdr k)] #:when (eq? (car f) 'rated)) (values (cadr f) (caddr f))))
  (define relations (for/hash ([r (clauses p 'related)]) (values (cadr r) (cons (caddr r) (cadddr r)))))
  (define checks (for/list ([c (clauses p 'check)]) (cdr c)))
  (define population (let ([x (one p 'population)]) (if x (for/hash ([f (cdr x)]) (values (car f) (cdr f))) (hash))))
  (define scale (let ([x (one p 'scale)]) (if x (map car (cdr x)) '())))
  (define groups (map group-record (clauses p 'group)))
  (define (sit options group history statement)
    (situation options facts objects ratings relations checks scale group population history statement readings lib (hash)))
  (define policy (cadr (need p 'answer-with)))
  (define (verdicts s) (for/list ([r tried]) (verdict (~a r) s r)))
  (define (first-answer vs) (or (for/first ([v vs] #:when (string? (hash-ref v 'answer))) (cons (hash-ref v 'answer) (hash-ref v 'rule))) (cons #f #f)))
  (define body
    (cond
      ;; a series of trials, predicted one at a time from earlier trials only
      [(one p 'sample)
       (define ctx (call-with-input-file (build-path here "data" (format "~a-context.json" (cadr (one p 'sample)))) read-json))
       (define trials (for/list ([t (hash-ref ctx 'trials)])
                        (hasheq 'trial (hash-ref t 'trial) 'deck (string->symbol (hash-ref t 'deck)) 'won (hash-ref t 'won) 'lost (hash-ref t 'lost))))
       (define options (cdr (need p 'choose-from)))
       (define (at t) (sit options #f (filter (lambda (x) (< (hash-ref x 'trial) t)) trials) #f))
       (define (actual t) (hash-ref (list-ref trials (sub1 t)) 'deck))
       (unless (and (pair? policy) (eq? (car policy) 'the-rule-that-best-replays)) (fail "a trial series needs (answer-with (the-rule-that-best-replays trials A to B))"))
       (define-values (a b) (values (list-ref policy 2) (list-ref policy 4)))
       (define scores (for/list ([r tried]) (cons r (for/sum ([t (in-range a (add1 b))]) (if (equal? (rule-answer r (at t)) (actual t)) 1 0)))))
       (define chosen (car (argmax cdr scores)))
       (define pr (cdr (need p 'predict)))
       (hasheq 'replay (for/list ([x scores]) (hasheq 'rule (~a (car x)) 'replayed (cdr x) 'of (add1 (- b a))))
               'chosen_rule (~a chosen)
               'decisions (for/list ([t (in-range (list-ref pr 1) (add1 (list-ref pr 3)))])
                            (define s (at t))
                            (decision-result (format "trial ~a" t) options (verdicts s) (rule-answer chosen s) chosen
                                             (format "answer: ~a, the rule that best replayed trials ~a-~a" chosen a b))))]
      ;; statements to rate on a scale
      [(and (one p 'predict) (pair? scale))
       (hasheq 'decisions
               (for/list ([stmt (cdr (one p 'predict))])
                 (define g (for/first ([x (cddr (need p 'group))] #:when (and (eq? (car x) 'statement) (equal? (cadr x) stmt)))
                             (hasheq 'name (cadr (need p 'group)) 'by '() 'people 1
                                     'shares (for/hash ([y (cddr x)]) (values (cadr y) (caddr y))))))
                 (define s (sit scale g '() stmt))
                 (define vs (verdicts s))
                 (unless (and (pair? policy) (eq? (car policy) 'if)) (fail "expected (answer-with (if CONDITION RULE RULE))"))
                 (define chosen (if (ev (cadr policy) (hash) s) (caddr policy) (cadddr policy)))
                 (decision-result stmt scale vs (rule-answer chosen s) chosen
                                  (format "~a of ~a check pairs answered as opposites"
                                          (length (filter (lambda (c) (call-definition 'answered-as-opposites (list c) s #t)) checks))
                                          (length checks)))))]
      ;; one decision, answered group by group, most detailed groups first
      [(and (pair? policy) (eq? (car policy) 'most-detailed-group-first))
       (define options (cdr (need p 'choose-from)))
       (define per-group (for/list ([g groups]) (cons g (sit options g '() #f))))
       (define vs (for/list ([x per-group]) (verdict (format "side-with-the-group: ~a" (hash-ref (car x) 'name)) (cdr x) 'side-with-the-group)))
       (define levels (sort (remove-duplicates (map (lambda (g) (length (hash-ref g 'by))) groups)) >))
       (define-values (answer note)
         (let loop ([ls levels])
           (cond [(null? ls) (values #f "no group has a clear majority")]
                 [else
                  (define here (for/list ([x per-group] #:when (= (length (hash-ref (car x) 'by)) (car ls))
                                          #:when (let ([a (rule-answer 'side-with-the-group (cdr x))]) (and a (not (pair? a)))))
                                 (cons (hash-ref (car x) 'name) (rule-answer 'side-with-the-group (cdr x)))))
                  (define distinct (remove-duplicates (map cdr here)))
                  (cond [(null? here) (loop (cdr ls))]
                        [(= 1 (length distinct)) (values (car distinct) (format "groups described by ~a attribute(s) agree" (car ls)))]
                        [else (values #f (format "conflict: ~a" (string-join (for/list ([x here]) (format "~a says ~a" (car x) (cdr x))) "; ")))])])))
       (hasheq 'decisions (list (decision-result "2020 vote" options vs answer (and answer "most-detailed-group-first") note)))]
      ;; one or more single decisions, first rule that answers
      [else
       (define items (if (pair? (clauses p 'trial))
                         (for/list ([t (clauses p 'trial)]) (cons (format "trial ~a" (cadr t)) (cdr (need t 'choose-from))))
                         (list (cons (if (one p 'group) "the triplet" "the choice") (cdr (need p 'choose-from))))))
       (unless (equal? policy '(first-rule-that-answers)) (fail "expected (answer-with (first-rule-that-answers))"))
       (hasheq 'decisions
               (for/list ([it items])
                 (define s (sit (cdr it) (and (pair? groups) (car groups)) '() #f))
                 (define vs (verdicts s))
                 (define fa (first-answer vs))
                 (decision-result (car it) (cdr it) vs (car fa) (cdr fa) "answer: the first rule, in the order tried, that gives a single answer")))]))
  (hash-set* body 'status "ok" 'kind (~a (cadr p)) 'question (let ([a (one p 'asks)]) (if a (cadr a) ""))))

(with-handlers ([exn:fail? (lambda (e) (write-json (hasheq 'status "rejected" 'reason (exn-message e))) (newline) (exit 1))])
  (write-json (run (read)))
  (newline))
