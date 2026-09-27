#lang racket/base
;; Decision search DSL, grammar v0.3 (see GRAMMAR.md): v0.2 plus (earliest L).
;; v0.1 plus search: a program declares its search space (rules to try, groups, alternative readings of vague
;; words); (explain NAME (observed ...)) runs every candidate in it and reports which reach the observed choice.
;; Rules, measures and meanings are written in a library file (library/*.dsl), never in this interpreter.
;; Every clause, operation, rule and policy is checked; anything unknown rejects the program.

(require json racket/list racket/string racket/format racket/runtime-path)
(provide run-forms)
(define-runtime-path here ".")
(define (fail fmt . args) (raise-user-error 'program (apply format fmt args)))

;; trace: what a candidate computed (scores compared, values named); missing: data a reading needed and did not find
(define current-trace (make-parameter #f))
(define current-missing (make-parameter #f))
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

;; What a rule depends on, found by reading its text: the vague words it applies and whether it uses the-group.
(define (dependencies lib readings expr)
  (define words (mutable-set))
  (define group? (box #f))
  (define seen (mutable-set))
  (let walk ([e expr])
    (cond [(eq? e 'the-group) (set-box! group? #t)]
          [(pair? e)
           (cond [(and (eq? (car e) 'applies) (pair? (cdr e)))
                  (set-add! words (cadr e))
                  (walk* (hash-ref (library-meanings lib) (cadr e) #f) walk seen (cadr e))
                  (for ([alt (hash-ref readings (cadr e) '())]) (walk (cdr alt)))   ; the program's own readings count too
                  (for-each walk (cddr e))]
                 [(and (eq? (car e) 'result-of) (pair? (cdr e)))
                  (define r (hash-ref (library-rules lib) (cadr e) #f))
                  (when (and r (not (set-member? seen (cadr e)))) (set-add! seen (cadr e)) (walk (hash-ref r 'answer)) (for-each walk (hash-ref r 'needs)))]
                 [(hash-has-key? (library-measures lib) (car e))
                  (walk* (hash-ref (library-measures lib) (car e)) walk seen (car e)) (for-each walk (cdr e))]
                 [else (for-each walk e)])]
          [else (void)]))
  (values (set->list words) (unbox group?)))
(define (walk* def walk seen name)
  (when (and def (not (set-member? seen name))) (set-add! seen name) (walk (cdr def))))
(define (mutable-set) (make-hash))
(define (set-add! s x) (hash-set! s x #t))
(define (set-member? s x) (hash-ref s x #f))
(define (set->list s) (hash-keys s))

;; ------------------------------------------------------------------ what one decision sees

(struct situation (options scale person population things groups group checks events now item readings choice lib
                   [cache #:mutable]))

(define (record fields) (for/hash ([f fields]) (values (car f) (if (= 2 (length f)) (cadr f) (cdr f)))))

(define (group-record g)
  (define body (cddr g))
  (define picks (clauses body 'picked))
  (define total (for/sum ([x picks]) (caddr x)))
  (define base
    (hasheq 'name (cadr g)
            'by (let ([b (one body 'by)]) (if b (cdr b) '()))
            'about (let ([a (one body 'about)]) (and a (cadr a)))
            'people (if (pair? picks) total (let ([p (one body 'people)]) (if p (cadr p) 0)))
            'shares (if (pair? picks)
                        (for/hash ([x picks]) (values (cadr x) (/ (caddr x) total)))
                        (for/hash ([x (clauses body 'share)]) (values (cadr x) (caddr x))))))
  ;; any other (FIELD VALUE) is a fact about the group, such as a typical price
  (for/fold ([r base]) ([f body] #:when (and (pair? f) (not (memq (car f) '(by about people picked share))) (= 2 (length f))))
    (hash-set r (car f) (cadr f))))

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
           [else e])]
    [(not (pair? e)) (fail "cannot read ~s" e)]
    [else
     (define h (car e))
     (define args (cdr e))
     (case h
       ;; read
       [(the)
        (cond [(and (= (length args) 5) (eq? (car args) 'share) (eq? (cadr args) 'of) (eq? (list-ref args 3) 'in))
               (let ([g (go (list-ref args 4))]) (and g (hash-ref (hash-ref g 'shares) (go (caddr args)) 0)))]
              [(and (= (length args) 3) (eq? (cadr args) 'of)) (field (go* (car args) env) (go (caddr args)) (caddr args) s)]
              [(and (pair? args) (eq? (car args) 'option)) (choose-option args env s)]
              [else (fail "unknown form (the ~s ...)" (car args))])]
       [(options) (cond [(null? args) (situation-options s)]
                        [(eq? (car args) 'except) (remove (go (cadr args)) (situation-options s))]
                        [else (fail "expected (options) or (options except X)")])]
       [(option) (list-ref (situation-options s) (sub1 (go (cadr args))))]
       [(last) (last (situation-options s))]
       [(earlier) (situation-events s)]
       [(latest) (let ([l (go (car args))]) (and (pair? l) (last l)))]
       [(earliest) (let ([l (go (car args))]) (and (pair? l) (car l)))]
       [(fields) (let ([r (as-record (go (cadr args)) s)]) (if r (sort (hash-keys r) symbol<?) '()))]
       [(all) (case (car args)
                [(check) (situation-checks s)]
                [(group) (situation-groups s)]
                [else (fail "unknown collection (all ~a)" (car args))])]
       [(largest) (let ([g (go (caddr args))]) (and g (apply max 0 (hash-values (hash-ref g 'shares)))))]
       [(list) args]                                                  ; a written list of names, e.g. (list low medium high)
       ;; compare, calculate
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
       ;; conditions, naming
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

(define (go* x env) (if (and (symbol? x) (hash-has-key? env x)) (hash-ref env x) x))

(define (as-record x s)
  (cond [(hash? x) x]
        [(or (symbol? x) (string? x)) (hash-ref (situation-things s) x #f)]
        [else #f]))

(define (field f x source-expr s)
  (define r (as-record x s))
  (define v (and r (hash-ref r f #f)))
  (when (and (not v) (current-missing) (memq source-expr '(person population the-group)))
    (set-box! (current-missing) (remove-duplicates (append (unbox (current-missing)) (list (format "the ~a of ~a" f source-expr))))))
  v)

(define (check-shape e shape)
  (unless (and (= (length (cdr e)) (length shape)) (for/and ([x (cdr e)] [p shape]) (or (eq? p '_) (eq? x p))))
    (fail "expected ~s, got ~s" (cons (car e) shape) e)))

(define (call-definition name vals s reading?)
  (define lib (situation-lib s))
  (define alts (and reading? (hash-ref (situation-readings s) name #f)))
  (define def (or (and alts (list-ref alts (hash-ref (situation-choice s) name 0)))
                  (hash-ref (library-measures lib) name #f)
                  (hash-ref (library-meanings lib) name #f)
                  (fail "unknown measure or meaning: ~a" name)))
  (unless (= (length (car def)) (length vals)) (fail "~a takes ~a value(s)" name (length (car def))))
  (ev (cdr def) (for/hash ([p (car def)] [v vals]) (values p v)) s))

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
  (when (opt 'among) (note! "among: ~a" (if (null? first-list) "none" (string-join (map ~a first-list) ", "))))
  (define pairs (let ([p (scored first-list)])
                  (if (and (null? p) (opt 'otherwise-among)) (scored (ev (opt 'otherwise-among) env s)) p)))
  (note! "~a: ~a" (if most? "most" "least")
         (if (null? pairs) "nothing to compare" (string-join (for/list ([p pairs]) (format "~a ~a" (car p) (show (cdr p)))) ", ")))
  (cond [(null? pairs) (if (and by-order? (pair? first-list)) (car first-list) #f)]
        [else (define best (apply (if most? max min) (map cdr pairs)))
              (define top (for/list ([p pairs] #:when (= (cdr p) best)) (car p)))
              (cond [(= 1 (length top)) (car top)] [by-order? (car top)] [else (cons 'tie top)])]))

(define (applicable? r s) (for/and ([n (hash-ref r 'needs)]) (and (ev n (hash) s) #t)))

;; A rule's answer in a situation, cached with its trace and the data it found missing.
(define (rule-answer name s)
  (define cache (situation-cache s))
  (cond [(hash-has-key? cache name) (hash-ref cache name)]
        [else (define r (or (hash-ref (library-rules (situation-lib s)) name #f) (fail "unknown rule: ~a" name)))
              (define t (box '()))
              (define m (box '()))
              (define a (parameterize ([current-trace t] [current-missing m])
                          (and (applicable? r s) (ev (hash-ref r 'answer) (hash) s))))
              (set-situation-cache! s (hash-set* cache name a (cons 'trace name) (unbox t) (cons 'missing name) (unbox m)))
              (note! "~a gives ~a" name (if (single a) (show a) "no single answer"))
              (let ([outer (current-missing)]) (when outer (set-box! outer (remove-duplicates (append (unbox outer) (unbox m))))))
              a]))

(define (single a) (and a (not (pair? a)) a))

(define (status a s name)
  (define r (hash-ref (library-rules (situation-lib s)) name))
  (define missing (hash-ref (situation-cache s) (cons 'missing name) '()))
  (cond [(not (applicable? r s)) "not applicable"]
        [(and (not a) (pair? missing)) (format "unavailable: needs ~a" (string-join missing ", "))]
        [(pair? a) (format "tie between ~a" (string-join (map ~a (cdr a)) " and "))]
        [(not a) "no answer"]
        [else "answers"]))

(define (verdict label s name)
  (define r (hash-ref (library-rules (situation-lib s)) name))
  (define a (rule-answer name s))
  (hasheq 'rule label 'answer (if (single a) (~a a) (json-null))
          'trace (hash-ref (situation-cache s) (cons 'trace name) '())
          'status (status a s name)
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
  ;; several (reads ...) of one word are alternative readings, most specific first
  (define readings
    (for/fold ([h (hash)]) ([r (clauses p 'reads)])
      (unless (and (= (length r) 4) (pair? (cadr r)) (eq? (caddr r) 'as)) (fail "expected (reads (WORD ARGS ...) as EXPRESSION)"))
      (unless (hash-has-key? (library-meanings lib) (car (cadr r))) (fail "~a is not a meaning in the library" (car (cadr r))))
      (hash-update h (car (cadr r)) (lambda (l) (append l (list (cons (cdr (cadr r)) (cadddr r))))) '())))
  (define oc (one p 'options))
  (define scale? (and oc (pair? (cdr oc)) (eq? (cadr oc) 'on-scale)))
  (define scale (if scale? (map car (cddr oc)) '()))
  (define declared (cond [(not oc) #f] [scale? scale] [else (cdr oc)]))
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
  (define pr (cdr (need p 'predict)))
  (define points
    (cond [(equal? pr '(once)) (list (list "the choice" declared #f #f))]
          [(and (pair? (car pr)) (eq? (caar pr) 'each) (eq? (cadar pr) 'trial))
           (define x (car pr))
           (for/list ([t (in-range (list-ref x 3) (add1 (list-ref x 5)))]) (list (format "trial ~a" t) declared t #f))]
          [(and (pair? (car pr)) (eq? (caar pr) 'each) (eq? (cadar pr) 'item))
           (for/list ([it (cdddr (car pr))])
             (if (pair? it) (list (string-join (map ~a it) ", ") it #f #f) (list (~a it) declared #f it)))]
          [else (fail "expected (predict once), (predict (each trial from A to B)) or (predict (each item in ...))")]))
  (for ([pt points]) (unless (second pt) (fail "no options for ~a" (first pt))))
  (program (cadr p) lib tried policy readings declared scale
           (record (let ([x (one p 'person)]) (if x (cdr x) '())))
           (record (let ([x (one p 'population)]) (if x (cdr x) '())))
           (for/hash ([t (clauses p 'thing)]) (values (cadr t) (record (cddr t))))
           (map group-record (clauses p 'group))
           (for/list ([c (clauses p 'check)]) (hasheq 'first (cadr c) 'relation (caddr c) 'second (cadddr c)))
           events order-field choice-field points))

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

;; ---------- predicting: the program's answer policy (as in v0.1)

(define (predict pg)
  (define tried (program-tried pg))
  (define policy (program-policy pg))
  (define groups (program-groups pg))
  (define (verdicts s) (for/list ([r tried]) (verdict (~a r) s r)))
  (define (first-answer vs)
    (or (for/first ([v vs] #:when (string? (hash-ref v 'answer))) (cons (hash-ref v 'answer) (hash-ref v 'rule))) (cons #f #f)))
  (define replay
    (and (eq? (car policy) 'the-rule-that-best-replays)
         (let ([a (list-ref policy 2)] [b (list-ref policy 4)])
           (for/list ([r tried])
             (cons r (for/sum ([t (in-range a (add1 b))])
                       (define actual (for/first ([e (program-events pg)] #:when (= (hash-ref e (program-order-field pg)) t))
                                        (hash-ref e (program-choice-field pg))))
                       (if (equal? (single (rule-answer r (sit pg (program-options pg) t #f))) actual) 1 0)))))))
  (define decisions
    (for/list ([pt (program-points pg)])
      (define-values (label options now item) (apply values pt))
      (define s (sit pg options now item))
      (case (car policy)
        [(first-rule-that-answers)
         (define vs (verdicts s)) (define fa (first-answer vs))
         (decision-result label options vs (car fa) (cdr fa) "answer: the first rule, in the order tried, that gives a single answer")]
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
         (define tied (for/list ([x replay] #:when (and (= (cdr x) (apply max (map cdr replay))) (not (eq? (car x) chosen)))) (car x)))
         (decision-result label options (verdicts s) (single (rule-answer chosen s)) chosen
                          (string-append (format "answer: ~a, the rule that best replayed trials ~a-~a" chosen (list-ref policy 2) (list-ref policy 4))
                                         (if (null? tied) ""
                                             (format " (tied with ~a; the order of try decides)" (string-join (map ~a tied) ", ")))))]
        [(if)
         (define holds? (ev (cadr policy) (hash) s))
         (define chosen (if holds? (caddr policy) (cadddr policy)))
         (decision-result label options (verdicts s) (single (rule-answer chosen s)) chosen
                          (format "condition ~a, so ~a" (if holds? "holds" "fails") chosen))]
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
         (decision-result label options vs answer (and answer "most-detailed-group-first") note)])))
  (define out (hasheq 'status "ok" 'grammar "search-v0.3" 'mode "predict" 'kind (~a (program-name pg)) 'decisions decisions))
  (if replay
      (hash-set* out 'replay (for/list ([x replay]) (hasheq 'rule (~a (car x)) 'replayed (cdr x) 'of (add1 (- (list-ref (program-policy pg) 4) (list-ref (program-policy pg) 2)))))
                 'chosen_rule (~a (car (argmax cdr replay))))
      out))

;; ---------- searching: every candidate in the declared space

;; A candidate is one rule from (try ...), with one group when the rule uses the-group, and one reading of each
;; vague word it applies that the program reads in more than one way. Search order: the most specific group and
;; readings first (groups defined by more fields; readings in the order written), then the order of (try ...).
(define (candidates pg options now item)
  (define lib (program-lib pg))
  (define groups (let ([gs (program-groups pg)])
                   (define mine (filter (lambda (g) (or (not (hash-ref g 'about)) (equal? (hash-ref g 'about) item))) gs))
                   (sort mine > #:key (lambda (g) (length (hash-ref g 'by))))))
  (define cs
    (for*/list ([r (program-tried pg)]
                [i (in-value (index-of (program-tried pg) r))]
                [deps (in-value (call-with-values
                                 (lambda () (dependencies lib (program-readings pg)
                                                          (let ([x (hash-ref (library-rules lib) r)]) (list (hash-ref x 'answer) (hash-ref x 'needs)))))
                                 cons))]
                [gchoice (in-list (if (and (cdr deps) (pair? groups)) (for/list ([g groups] [k (in-naturals)]) (cons g k)) (list (cons 'default 0))))]
                [rchoice (in-list (reading-choices (program-readings pg) (car deps)))])
      (define s (sit pg options now item (car gchoice) (car rchoice)))
      (define a (rule-answer r s))
      (hasheq 'rule (~a r)
              'group (if (eq? (car gchoice) 'default) (json-null) (hash-ref (car gchoice) 'name))
              'readings (cdr rchoice)
              'label (string-join (append (list (~a r))
                                          (if (eq? (car gchoice) 'default) '() (list (format "group: ~a" (hash-ref (car gchoice) 'name))))
                                          (for/list ([d (cdr rchoice)]) (format "~a read as ~a" (hash-ref d 'word) (hash-ref d 'reading))))
                                  "; ")
              'answer (if (single a) (~a a) (json-null))
              'status (status a s r)
              'trace (hash-ref (situation-cache s) (cons 'trace r) '())
              'specificity (+ (cdr gchoice) (for/sum ([d (in-list (hash-values (car rchoice)))]) d))
              'order i)))
  (sort cs (lambda (a b) (or (< (hash-ref a 'specificity) (hash-ref b 'specificity))
                             (and (= (hash-ref a 'specificity) (hash-ref b 'specificity)) (< (hash-ref a 'order) (hash-ref b 'order)))))))

;; every combination of readings for the words that have several; each reading described by its position and text
(define (reading-choices readings words)
  (define multi (filter (lambda (w) (> (length (hash-ref readings w '())) 1)) (sort words symbol<?)))
  (let loop ([ws multi])
    (if (null? ws)
        (list (cons (hash) '()))
        (for*/list ([rest (loop (cdr ws))] [k (in-range (length (hash-ref readings (car ws))))])
          (define def (list-ref (hash-ref readings (car ws)) k))
          (cons (hash-set (car rest) (car ws) k)
                (cons (hasheq 'word (~a (car ws)) 'reading (format "~s" (cdr def)) 'position (add1 k)) (cdr rest)))))))

(define (candidate->verdict c)
  (hasheq 'rule (hash-ref c 'label) 'answer (hash-ref c 'answer) 'trace (hash-ref c 'trace) 'status (hash-ref c 'status)
          'why (hash-ref c 'status) 'uses '()))

(define (explain pg observed)
  (define points (program-points pg))
  (unless (= (length observed) (length points))
    (fail "(observed ...) needs ~a answer(s), one per predicted decision; got ~a" (length points) (length observed)))
  (hasheq 'status "ok" 'grammar "search-v0.3" 'mode "explain" 'kind (~a (program-name pg))
          'decisions
          (for/list ([pt points] [obs observed])
            (define-values (label options now item) (apply values pt))
            (define cs (candidates pg options now item))
            (define want (~a obs))
            (unless (member want (map ~a options)) (fail "observed ~a is not one of the options for ~a" want label))
            (define paths (filter (lambda (c) (equal? (hash-ref c 'answer) want)) cs))
            (define reachable (remove-duplicates (filter string? (map (lambda (c) (hash-ref c 'answer)) cs))))
            (hasheq 'label label 'observed want 'options (map ~a options)
                    'candidates cs
                    'paths (map (lambda (c) (hash-ref c 'label)) paths)
                    'reachable reachable
                    'verdict (cond [(pair? paths) (format "explained: ~a of ~a candidates reach ~a; first in search order: ~a"
                                                          (length paths) (length cs) want (hash-ref (car paths) 'label))]
                                   [else (format "no path: none of the ~a candidates reaches ~a; they give ~a"
                                                 (length cs) want (if (null? reachable) "no single answer" (string-join reachable ", ")))])))))

;; ------------------------------------------------------------------ top level

;; forms: zero or more (decision ...) programs, then the form to run: a (decision ...) to predict, or
;; (explain NAME (observed X ...)) to search the named program's space for the observed choice(s).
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
