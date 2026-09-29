#lang racket/base
;; functional-v0.2: rules with conditions and actions, and a search that chains them.
;; Design: design/functional-v0.1/NOTE.md and design/functional-v0.2/.
;; New in v0.2: the output lists distinct paths, not every derivation (see `distinct paths` below).
;;
;; A library declares predicates (each with an arity and a kind), general facts, constants and rules.
;;   kind person  : evidence about the people in the decision. Open world: no matching fact means UNKNOWN,
;;                  which blocks the condition and names what is needed. A fact may be stated false.
;;   kind world   : the options, their properties, and general knowledge. Closed world.
;;   kind derived : only rules add these. Closed world. A program may not state them.
;; A rule:  (rule NAME (says "...") (source "...") (when CONDITION ...) (then ACTION ...))
;;   CONDITION : (PRED ARG ...) | (no (PRED ARG ...)) | (only-remaining ?o)
;;   ACTION    : (add (PRED ARG ...)) with PRED derived | (choose ?o)
;; A program:
;;   (decision NAME (uses LIB) (asks "...")
;;     (options (OPT (PROP VALUE) ...) ...)          ; each becomes (option OPT) and (PROP OPT VALUE)
;;     (facts (fact (PRED ARG ...) (words "...") (evidence ID)) (fact (not (PRED ARG ...)) ...) ...)
;;           a fact with (hypothesis "the other reading") is an assumption: the search runs with and without
;;           each hypothesis, and every chain says which hypotheses it assumes true or false
;;     (targets (target OPTION (words "...") (evidence ID) (turn N)) ...)   ; never visible to rules
;;           OPTION may be (one-of O1 O2 ...), for a statement such as "I will donate" that names no amount.
;;           The person's statements constrain the chains (Norman, 2026-09-28): a chain whose choice contradicts
;;           the binding statement (the latest by turn) fails and is excluded from the prediction.
;;     (answer-with most-specific-chain))            ; or all-chains
;; Output: every chain of rule firings ending in a choice; every chain ruling an option out (eliminations);
;; the rules blocked by unknown facts and what they need,
;; the prediction, and which chains reproduce the targets.
(require racket/list racket/string racket/set)
(provide run-program load-library)

(define (fail fmt . args) (raise (exn:fail (apply format fmt args) (current-continuation-marks))))
(define (var? x) (and (symbol? x) (let ([s (symbol->string x)]) (and (> (string-length s) 1) (char=? #\? (string-ref s 0))))))
(define (clause form key) (for/first ([c (cdr form)] #:when (and (pair? c) (eq? (car c) key))) c))
(define (clauses form key) (for/list ([c (cdr form)] #:when (and (pair? c) (eq? (car c) key))) c))
(define (clause-value form key) (let ([c (clause form key)]) (and c (pair? (cdr c)) (cadr c))))

;; ------------------------------------------------------------------------------------------------ library

(define BUILTIN
  ;; name -> (arity . kind); kind-of is reflexive; only-remaining is a condition, not a stored fact
  (hash 'option '(1 . world) 'kind-of '(2 . world) 'only-remaining '(1 . builtin)))

(struct lib (name preds consts facts rules cats conflicts options) #:transparent)
(define CATEGORIES '(event state belief preference habit bias))
(struct rule (name says source conds actions stratum) #:transparent)

(define (library-path name dir)
  ;; a name is looked up in ./library; a string is a file path relative to the current directory
  (define p (if (string? name) (string->path name) (build-path dir "library" (format "~a.dsl" name))))
  (if (file-exists? p) p (fail "library ~a not found (looked for ~a)" name p)))

(define (read-forms path)
  (with-input-from-file path (lambda () (let loop ([acc '()]) (define f (read)) (if (eof-object? f) (reverse acc) (loop (cons f acc)))))))

(define (load-library name dir)
  (define form (let ([fs (read-forms (library-path name dir))]) (if (and (= 1 (length fs)) (pair? (car fs)) (eq? (caar fs) 'library)) (car fs) (fail "library ~a: expected one (library ...) form" name))))
  ;; v0.2: universal knowledge is layered (Norman: global, domain or scenario "universal"). A library may extend
  ;; another; it inherits the parent's predicates, constants, world facts, rules, conflicts and options.
  (define parent (let ([e (clause-value form 'extends)]) (and e (load-library e dir))))
  (define preds
    (for/fold ([h (if parent (lib-preds parent) BUILTIN)]) ([p (clauses form 'predicate)])
      (unless (and (>= (length p) 5) (symbol? (cadr p)) (exact-nonnegative-integer? (caddr p)) (memq (cadddr p) '(person world derived statement)))
        (fail "predicate declaration must be (predicate NAME ARITY person|world|derived|statement [(category C)] (says \"...\")): ~s" p))
      (when (hash-ref h (cadr p) #f) (fail "predicate ~a declared twice" (cadr p)))
      (hash-set h (cadr p) (cons (caddr p) (cadddr p)))))
  ;; v0.2: a person predicate may declare its category (event, state, belief, preference, habit, bias)
  (define cats
    (for/fold ([h (if parent (lib-cats parent) (hash))]) ([p (clauses form 'predicate)] #:when (clause p 'category))
      (define c (clause-value p 'category))
      (unless (and (eq? (cadddr p) 'person) (memq c CATEGORIES))
        (fail "predicate ~a: (category ~a) is for person predicates, one of ~a" (cadr p) c CATEGORIES))
      (hash-set h (cadr p) c)))
  (define consts (set-union (if parent (lib-consts parent) (set)) (list->set (cons 'person (append* (map cdr (clauses form 'constants)))))))
  (define facts
    (for/list ([f (clauses form 'fact)])
      (define p (cadr f))
      (check-atom p preds "library fact")
      (unless (eq? (cdr (hash-ref preds (car p))) 'world) (fail "library fact ~s: only world facts may be stated in a library" p))
      (unless (clause-value f 'source) (fail "library fact ~s has no (source ...)" p))
      p))
  (define all-facts (append (if parent (lib-facts parent) '()) facts))
  (define rules (append (if parent (lib-rules parent) '()) (for/list ([r (clauses form 'rule)]) (parse-rule r preds consts))))
  ;; statements are never read by rules (a statement is not a fact)
  (for* ([r rules] [c (rule-conds r)])
    (define a (if (eq? (car c) 'no) (cadr c) c))
    (when (eq? (cdr (hash-ref preds (car a) '(0 . none))) 'statement)
      (fail "rule ~a reads ~a, a statement; statements constrain chains and are never read by rules" (rule-name r) (car a))))
  ;; (conflicts STATEMENT-ATOM ATOM): a chain using ATOM contradicts the statement, and fails
  (define conflicts
    (for/list ([c (clauses form 'conflicts)])
      (unless (memv (length c) '(3 4)) (fail "conflicts must be (conflicts (STATEMENT ...) (PRED ...) [(when WORLD-ATOM ...)]): ~s" c))
      (check-atom (cadr c) preds "conflicts") (check-atom (caddr c) preds "conflicts")
      (unless (eq? (cdr (hash-ref preds (car (cadr c)))) 'statement) (fail "conflicts: the first atom must be a statement: ~s" c))
      (define conds (if (= (length c) 4) (cdr (cadddr c)) '()))
      (for ([w conds]) (check-atom w preds "conflicts (when ...)")
        (unless (eq? (cdr (hash-ref preds (car w))) 'world) (fail "conflicts: (when ...) may test only world facts: ~s" c)))
      (list (cadr c) (caddr c) conds)))
  (define options (let ([o (clause form 'options)]) (if o (cdr o) (if parent (lib-options parent) '()))))
  (lib (cadr form) preds consts all-facts (stratify rules preds) cats (append (if parent (lib-conflicts parent) '()) conflicts) options))

(define (check-atom a preds where)
  (unless (and (pair? a) (symbol? (car a))) (fail "~a: expected (PREDICATE ARG ...), got ~s" where a))
  (define d (hash-ref preds (car a) #f))
  (unless d (fail "~a: predicate ~a is not declared in the library" where (car a)))
  (unless (= (car d) (length (cdr a))) (fail "~a: ~a takes ~a argument(s), got ~s" where (car a) (car d) a)))

(define (parse-rule r preds consts)
  (define name (and (pair? (cdr r)) (cadr r)))
  (unless (symbol? name) (fail "rule without a name: ~s" r))
  (define says (clause-value r 'says)) (define source (clause-value r 'source))
  (unless (string? says) (fail "rule ~a has no (says \"...\")" name))
  (unless (string? source) (fail "rule ~a has no (source \"...\")" name))
  (define conds (let ([c (clause r 'when)]) (if c (cdr c) (fail "rule ~a has no (when ...)" name))))
  (define acts (let ([c (clause r 'then)]) (if (and c (pair? (cdr c))) (cdr c) (fail "rule ~a has no (then ...)" name))))
  (define where (format "rule ~a" name))
  (define (check-args a)   ; every argument is a variable, a declared constant, a string or a number
    (for ([x (cdr a)] #:unless (or (var? x) (string? x) (number? x) (set-member? consts x)))
      (fail "~a: ~a is neither a variable nor a declared constant (in ~s)" where x a)))
  ;; conditions, left to right, tracking which variables are bound
  (define bound
    (for/fold ([bound (seteq)]) ([c conds])
      (cond
        [(and (pair? c) (eq? (car c) 'no))
         (unless (= (length c) 2) (fail "~a: (no ...) takes one pattern: ~s" where c))
         (check-atom (cadr c) preds where) (check-args (cadr c))
         (for ([x (cdadr c)] #:when (and (var? x) (not (set-member? bound x))))
           (fail "~a: variable ~a in ~s must be bound by an earlier condition" where x c))
         bound]
        [else
         (check-atom c preds where) (check-args c)
         (for/fold ([b bound]) ([x (cdr c)]) (if (var? x) (set-add b x) b))])))
  (for ([a acts])
    (cond
      [(and (pair? a) (eq? (car a) 'add) (= (length a) 2))
       (check-atom (cadr a) preds where) (check-args (cadr a))
       (unless (eq? (cdr (hash-ref preds (car (cadr a)))) 'derived)
         (fail "~a: may only add derived facts; ~a is ~a" where (car (cadr a)) (cdr (hash-ref preds (car (cadr a))))))
       (for ([x (cdadr a)] #:when (and (var? x) (not (set-member? bound x)))) (fail "~a: variable ~a in (then ...) is not bound in (when ...)" where x))]
      [(and (pair? a) (eq? (car a) 'choose) (= (length a) 2))
       (define o (cadr a))
       (unless (or (and (var? o) (set-member? bound o)) (and (symbol? o) (not (var? o))))
         (fail "~a: (choose ~a): variable not bound in (when ...)" where o))]
      [else (fail "~a: an action is (add (PRED ...)) or (choose OPTION), got ~s" where a)]))
  (rule name says source conds acts #f))

;; A rule that adds P comes after every rule it reads positively, and strictly after every rule that adds a
;; predicate it tests with (no ...) or only-remaining (which reads ruled-out). Choice rules come last.
(define (stratify rules preds)
  (define (reads r) (for/list ([c (rule-conds r)])
                      (cond [(eq? (car c) 'no) (cons (car (cadr c)) #t)]
                            [(eq? (car c) 'only-remaining) (cons 'ruled-out #t)]
                            [else (cons (car c) #f)])))
  (define (adds r) (for/list ([a (rule-actions r)] #:when (eq? (car a) 'add)) (car (cadr a))))
  (define limit (+ 2 (hash-count preds)))
  (define level
    (let loop ([level (hash)] [round 0])
      (when (> round limit) (fail "the library has a cycle through (no ...): a rule depends on the absence of something it helps derive"))
      (define next
        (for*/fold ([lv level]) ([r rules] [h (adds r)])
          (define need (for/fold ([m 0]) ([rd (reads r)]) (max m (+ (hash-ref lv (car rd) 0) (if (cdr rd) 1 0)))))
          (if (> need (hash-ref lv h 0)) (hash-set lv h need) lv)))
      (if (equal? next level) level (loop next (add1 round)))))
  (define top (add1 (for/fold ([m 0]) ([v (hash-values level)]) (max m v))))
  (for/list ([r rules])
    (struct-copy rule r [stratum (if (null? (adds r)) top (for/fold ([m 0]) ([h (adds r)]) (max m (hash-ref level h 0))))])))

;; ------------------------------------------------------------------------------------------------ program

(struct base (atom truth words evidence hypothesis alternative) #:transparent)

(define PROGRAM-CLAUSES '(uses asks options facts targets statements answer-with))

(define (parse-program form L)
  (define preds (lib-preds L))
  ;; a program holds facts, preferences and options only: a (rule ...) or anything else is rejected, not ignored
  (for ([c (cddr form)])
    (unless (and (pair? c) (memq (car c) PROGRAM-CLAUSES))
      (fail "a program may contain only ~a; rules belong in the shared library: ~s"
            (string-join (map symbol->string PROGRAM-CLAUSES) ", ") (if (pair? c) (car c) c))))
  (define options
    (for/list ([o (let ([c (clause form 'options)]) (cond [c (cdr c)] [(pair? (lib-options L)) (lib-options L)] [else (fail "program has no (options ...), and its library gives none")]))])
      (unless (and (pair? o) (symbol? (car o))) (fail "option must be (NAME (PROPERTY VALUE) ...): ~s" o))
      o))
  (when (< (length options) 2) (fail "a decision needs at least two options"))
  (define option-facts
    (append* (for/list ([o options])
               (cons (list 'option (car o))
                     (for/list ([p (cdr o)])
                       (define a (list (car p) (car o) (cadr p)))
                       (check-atom a preds (format "option ~a" (car o)))
                       (unless (eq? (cdr (hash-ref preds (car p))) 'world) (fail "option ~a: property ~a must be a world predicate" (car o) (car p)))
                       a)))))
  (define facts
    (for/list ([f (cdr (or (clause form 'facts) '(facts)))])
      (unless (and (pair? f) (eq? (car f) 'fact) (pair? (cdr f))) (fail "expected (fact (PRED ARG ...) (words ...) (evidence ...)): ~s" f))
      (define-values (atom truth) (if (and (pair? (cadr f)) (eq? (car (cadr f)) 'not)) (values (cadr (cadr f)) #f) (values (cadr f) #t)))
      (check-atom atom preds "program fact")
      (define kind (cdr (hash-ref preds (car atom))))
      (when (eq? kind 'derived) (fail "program fact ~s: ~a is derived; only rules may conclude it" atom (car atom)))
      (when (eq? kind 'statement) (fail "program fact ~s: ~a is a statement; it goes in (statements ...), never in the facts" atom (car atom)))
      (when (and (eq? kind 'world) (not truth)) (fail "program fact ~s: world facts are closed-world; omit it instead of stating it false" atom))
      (define words (clause-value f 'words))
      (when (and (eq? kind 'person) (not (string? words))) (fail "person fact ~s needs (words \"...\")" atom))
      (define hyp (clause-value f 'hypothesis))
      (when (and hyp (not (string? hyp))) (fail "program fact ~s: (hypothesis \"...\") names the other reading" atom))
      ;; v0.2: an alternative reading of the same words; the search runs with one reading or the other, never neither
      (define alt (clause-value f 'alternative))
      (when alt (check-atom alt preds "alternative")
        (unless (eq? (cdr (hash-ref preds (car alt))) (cdr (hash-ref preds (car atom)))) (fail "program fact ~s: the alternative must be of the same kind" atom)))
      (when (and alt (not hyp)) (fail "program fact ~s: an (alternative ...) needs (hypothesis \"...\") saying why the words admit it" atom))
      (when (and hyp (not alt) (eq? (hash-ref (lib-cats L) (car atom) #f) 'event))
        (fail "program fact ~s: an event happened and cannot be a hypothesis; if its reading is uncertain, give the other reading as (alternative (PRED ...))" atom))
      (base atom truth words (clause-value f 'evidence) hyp alt)))
  (define targets
    (for/list ([t (cdr (or (clause form 'targets) '(targets)))] [i (in-naturals)])
      (unless (and (pair? t) (eq? (car t) 'target) (pair? (cdr t))) (fail "target must be (target OPTION ...): ~s" t))
      (define named (if (and (pair? (cadr t)) (eq? (car (cadr t)) 'one-of)) (cdr (cadr t)) (list (cadr t))))
      (for ([o named]) (unless (memq o (map car options)) (fail "target must name options: ~s" t)))
      (define turn (clause-value t 'turn))
      (when (and turn (not (exact-nonnegative-integer? turn))) (fail "target (turn N) must be a number: ~s" t))
      (hasheq 'option (string-join (map symbol->string named) " or ") 'options (map symbol->string named)
              'words (or (clause-value t 'words) "") 'evidence (format "~a" (or (clause-value t 'evidence) ""))
              'turn (or turn 'null) 'order i)))
  ;; v0.2: statements other than the choice, such as approval, constrain what chains may rest on
  (define approvals
    (for/list ([s (cdr (or (clause form 'statements) '(statements)))])
      (unless (and (pair? s) (eq? (car s) 'approval) (pair? (cdr s))) (fail "a statement must be (approval (PRED ...) (words ...) ...): ~s" s))
      (check-atom (cadr s) preds "statement")
      (unless (eq? (cdr (hash-ref preds (car (cadr s)))) 'statement) (fail "statement ~s: ~a is not declared a statement" s (car (cadr s))))
      (hasheq 'atom (cadr s) 'words (or (clause-value s 'words) "") 'evidence (format "~a" (or (clause-value s 'evidence) "")))))
  (values options option-facts facts targets approvals))

;; ------------------------------------------------------------------------------------------------ matching

(define (walk x b) (if (var? x) (hash-ref b x x) x))
(define (subst a b) (cons (car a) (map (lambda (x) (walk x b)) (cdr a))))
(define (unify pat fact b)
  (and (= (length pat) (length fact)) (eq? (car pat) (car fact))
       (let loop ([ps (cdr pat)] [fs (cdr fact)] [b b])
         (cond [(null? ps) b]
               [(var? (car ps)) (define v (hash-ref b (car ps) #f))
                                (cond [(not v) (loop (cdr ps) (cdr fs) (hash-set b (car ps) (car fs)))]
                                      [(equal? v (car fs)) (loop (cdr ps) (cdr fs) b)]
                                      [else #f])]
               [(equal? (car ps) (car fs)) (loop (cdr ps) (cdr fs) b)]
               [else #f]))))

;; state: true facts (hash atom -> 'base | list of derivations), false person facts (set)
;; A match result is (ok bindings premises) or (blocked need-atom). Premises are atoms, or (no ATOM) notes.
(struct ok (b premises) #:transparent)
(struct blocked (need) #:transparent)

(define (match-conds conds b premises S preds options)
  (define true-facts (car S)) (define false-facts (cdr S))
  (if (null? conds)
      (list (ok b (reverse premises)))
      (let* ([c (car conds)] [rest (cdr conds)])
        (cond
          [(eq? (car c) 'no)
           (define a (subst (cadr c) b))
           (define kind (cdr (hash-ref preds (car a))))
           (cond [(hash-ref true-facts a #f) '()]
                 [(and (eq? kind 'person) (not (set-member? false-facts a))) (list (blocked a))]
                 [else (match-conds rest b (cons (list 'no a) premises) S preds options)])]
          [(eq? (car c) 'only-remaining)
           (define left (for/list ([o options] #:unless (hash-ref true-facts (list 'ruled-out o) #f)) o))
           (cond [(= 1 (length left))
                  (define b2 (unify c (list 'only-remaining (car left)) b))
                  (if b2
                      (match-conds rest b2 (append (reverse (for/list ([o options] #:unless (eq? o (car left))) (list 'ruled-out o))) premises) S preds options)
                      '())]
                 [else '()])]
          [(and (eq? (car c) 'kind-of) (let ([x (walk (cadr c) b)] [y (walk (caddr c) b)]) (and (not (var? x)) (or (equal? x y) (var? y)))))
           ;; reflexive: (kind-of g g) holds for any bound g, alongside the stated kind-of facts
           (define x (walk (cadr c) b))
           (define refl (let ([b2 (unify c (list 'kind-of x x) b)]) (if b2 (match-conds rest b2 premises S preds options) '())))
           (append refl (match-stored c rest b premises S preds options #:allow-empty #t))]
          [else (match-stored c rest b premises S preds options)]))))

(define (match-stored c rest b premises S preds options #:allow-empty [allow-empty #f])
  (define true-facts (car S)) (define false-facts (cdr S))
  (define kind (cdr (hash-ref preds (car c))))
  (define hits (for*/list ([f (in-hash-keys true-facts)] [b2 (in-value (unify c f b))] #:when b2) (cons f b2)))
  (cond
    [(pair? hits) (append* (for/list ([h hits]) (match-conds rest (cdr h) (cons (car h) premises) S preds options)))]
    [allow-empty '()]
    [(and (eq? kind 'person) (not (for/or ([f (in-set false-facts)]) (unify c f b)))) (list (blocked (subst c b)))]
    [else '()]))

;; ------------------------------------------------------------------------------------------------ search

(struct firing (rule b premises action) #:transparent)

(define (search L option-names option-facts facts)
  (define preds (lib-preds L))
  (define true-facts (make-hash))
  (for ([a (append (lib-facts L) option-facts)]) (hash-set! true-facts a 'base))
  (for ([f facts] #:when (base-truth f)) (hash-set! true-facts (base-atom f) 'base))
  (define false-facts (for/set ([f facts] #:unless (base-truth f)) (base-atom f)))
  (define blocks (make-hash))        ; rule name -> set of needed atoms
  (define choices '())
  (define strata (sort (remove-duplicates (map rule-stratum (lib-rules L))) <))
  (for ([s strata])
    (define rs (filter (lambda (r) (= s (rule-stratum r))) (lib-rules L)))
    (let loop ()
      (define changed #f)
      (for ([r rs])
        (for ([res (match-conds (rule-conds r) (hasheq) '() (cons true-facts false-facts) preds option-names)])
          (cond
            [(blocked? res) (hash-update! blocks (rule-name r) (lambda (st) (set-add st (blocked-need res))) (set))]
            [else
             (for ([a (rule-actions r)])
               (case (car a)
                 [(add)
                  (define atom (subst (cadr a) (ok-b res)))
                  (define d (firing r (ok-b res) (ok-premises res) (list 'add atom)))
                  (define old (hash-ref true-facts atom '()))
                  (unless (or (eq? old 'base) (member d old))
                    (hash-set! true-facts atom (cons d old)) (set! changed #t))]
                 [(choose)
                  (define o (walk (cadr a) (ok-b res)))
                  (unless (memq o option-names) (fail "rule ~a chose ~a, which is not an option" (rule-name r) o))
                  (define d (firing r (ok-b res) (ok-premises res) (list 'choose o)))
                  (unless (member d choices) (set! choices (cons d choices)))]))])))
      (when changed (loop))))
  (values true-facts (reverse choices) blocks))

;; Every way to expand a firing into a chain: each derived premise is replaced by one of its derivations.
(define CAP 50)
(define (chains-of d true-facts)
  (define (expand d seen)
    (define parts
      (for/list ([p (firing-premises d)] #:unless (eq? (car p) 'no))
        (define v (hash-ref true-facts p 'base))
        (if (eq? v 'base) (list (list (list 'fact p)))
            (append* (for/list ([d2 v] #:unless (memq d2 seen)) (expand d2 (cons d2 seen)))))))
    (define combos (for/fold ([acc '(())]) ([alts parts]) (take-up-to (for*/list ([a acc] [x alts]) (append a x)) CAP)))
    (for/list ([c combos]) (append c (list (list 'fire d)))))
  (define (take-up-to l n) (if (> (length l) n) (take l n) l))
  (for/list ([c (expand d (list d))]) (remove-duplicates c)))

;; ------------------------------------------------------------------------------------------------ output

(define (atom->string a) (string-join (map (lambda (x) (format "~a" x)) a) " " #:before-first "(" #:after-last ")"))

(define (render-chain chain facts preds)
  (define by-atom (for/hash ([f facts]) (values (base-atom f) f)))
  (define used (for/list ([step chain] #:when (eq? (car step) 'fact)) (cadr step)))
  (define person-used (filter (lambda (a) (eq? (cdr (hash-ref preds (car a))) 'person)) used))
  (hasheq
   'steps (for/list ([step chain] #:when (eq? (car step) 'fire))
            (define d (cadr step))
            (hasheq 'rule (symbol->string (rule-name (firing-rule d)))
                    'says (rule-says (firing-rule d))
                    'uses (map (lambda (p) (if (eq? (car p) 'no) (string-append "no " (atom->string (cadr p))) (atom->string p))) (firing-premises d))
                    (car (firing-action d)) (if (eq? (car (firing-action d)) 'add) (atom->string (cadr (firing-action d))) (symbol->string (cadr (firing-action d))))))
   'facts (for/list ([a used])
            (define f (hash-ref by-atom a #f))
            (hasheq 'fact (atom->string a) 'kind (symbol->string (cdr (hash-ref preds (car a))))
                    'words (if f (or (base-words f) "") "") 'evidence (if (and f (base-evidence f)) (format "~a" (base-evidence f)) "")))
   'person_facts (length (remove-duplicates person-used))))

(define MAX-HYPOTHESES 6)

(define (run-program form dir)
  (unless (and (pair? form) (eq? (car form) 'decision) (symbol? (cadr form))) (fail "expected (decision NAME ...)"))
  (define L (load-library (or (clause-value form 'uses) (fail "program has no (uses LIBRARY)")) dir))
  (define-values (options option-facts facts targets approvals) (parse-program form L))
  (define option-names (map car options))
  (define preds (lib-preds L))
  (define hyps (filter base-hypothesis facts))
  (define facts+alts (append facts (for/list ([f facts] #:when (base-alternative f)) (struct-copy base f [atom (base-alternative f)]))))
  (when (> (length hyps) MAX-HYPOTHESES) (fail "at most ~a hypothesis facts per program" MAX-HYPOTHESES))
  (define subsets (for/list ([mask (in-range (expt 2 (length hyps)))])
                    (for/list ([h hyps] [i (in-naturals)] #:when (bitwise-bit-set? mask i)) h)))
  ;; run the search once per set of hypotheses held true; a chain's identity is its option and steps
  (define found (make-hash))   ; chain -> list of subsets it was found under
  (define found-out (make-hash)) ; chain ruling an option out -> list of subsets
  (define blocks-all (make-hash))
  (for ([in subsets])
    (define fs (append (filter (lambda (f) (or (not (base-hypothesis f)) (memq f in))) facts)
                       (for/list ([f facts] #:when (and (base-hypothesis f) (base-alternative f) (not (memq f in))))
                         (struct-copy base f [atom (base-alternative f)] [hypothesis #f] [alternative #f]))))
    (define-values (true-facts choices blocks) (search L option-names option-facts fs))
    (for ([(k v) blocks]) (hash-update! blocks-all k (lambda (st) (set-union st v)) (set)))
    (for* ([d choices] [c (chains-of d true-facts)])
      (define ch (hash-set (render-chain c facts+alts preds) 'option (symbol->string (cadr (firing-action d)))))
      (hash-update! found ch (lambda (l) (cons in l)) '()))
    ;; how each ruled-out option was ruled out: these rules shape the result but never appear in a chain to a choice
    (for* ([(atom v) true-facts] #:when (and (eq? (car atom) 'ruled-out) (pair? v)) [d v] [c (chains-of d true-facts)])
      (define ch (hash-set (render-chain c facts+alts preds) 'option (symbol->string (cadr atom))))
      (hash-update! found-out ch (lambda (l) (cons in l)) '())))
  (define (assumptions subs)
    (for*/list ([h hyps]
                [holds-in (in-value (for/and ([s subs]) (memq h s)))]
                [holds-out (in-value (for/and ([s subs]) (not (memq h s))))]
                #:when (or holds-in holds-out))
      (hasheq 'fact (atom->string (base-atom h)) 'assumed (if holds-in "true" "false") 'other_reading (base-hypothesis h)
              'alternative (if (base-alternative h) (atom->string (base-alternative h)) 'null))))
  (define chains
    (sort (for/list ([(ch subs) found]) (hash-set ch 'assumes (assumptions subs)))
          (lambda (a b) (or (string<? (hash-ref a 'option) (hash-ref b 'option))
                            (and (string=? (hash-ref a 'option) (hash-ref b 'option)) (> (hash-ref a 'person_facts) (hash-ref b 'person_facts)))))))
  ;; distinct paths (Norman, 2026-09-29: "It's OK to reach the same conclusion, but the path should be a little
  ;; different"). Chains that reach the same option by the same kind of path, from the same facts about the person,
  ;; under the same assumptions, are one path: the shortest is kept, and `variants` counts the rest. A path's kind is
  ;; `support` (a rule chooses the option for a reason) or `elimination` (every other option was ruled out).
  (define elim-rules (for/list ([r (lib-rules L)] #:when (for/or ([c (rule-conds r)]) (eq? (car c) 'only-remaining)))
                       (symbol->string (rule-name r))))
  (define (path-kind c) (if (member (hash-ref (last (hash-ref c 'steps)) 'rule) elim-rules) "elimination" "support"))
  (define (person-set c) (sort (for/list ([f (hash-ref c 'facts)] #:when (equal? (hash-ref f 'kind) "person")) (hash-ref f 'fact)) string<?))
  (define (assume-key c) (sort (for/list ([a (hash-ref c 'assumes)]) (string-append (hash-ref a 'fact) "=" (hash-ref a 'assumed))) string<?))
  (define all-derivations (length chains))
  (let ([groups (make-hash)])
    (for ([c chains]) (hash-update! groups (list (hash-ref c 'option) (path-kind c) (person-set c) (assume-key c)) (lambda (l) (cons c l)) '()))
    (set! chains
          (sort (for/list ([(k cs) groups])
                  (hash-set* (argmin (lambda (c) (length (hash-ref c 'steps))) cs) 'kind (cadr k) 'variants (length cs)))
                (lambda (a b) (or (string<? (hash-ref a 'option) (hash-ref b 'option))
                                  (and (string=? (hash-ref a 'option) (hash-ref b 'option))
                                       (> (hash-ref a 'person_facts) (hash-ref b 'person_facts))))))))
  ;; approvals constrain what a chain may rest on: a chain using an atom that conflicts with an approval fails
  (define (atom-of str) (with-handlers ([exn:fail? (lambda (e) #f)]) (read (open-input-string str))))
  (define (used-atoms c)
    (filter pair? (map atom-of (append (for/list ([f (hash-ref c 'facts)]) (hash-ref f 'fact))
                                       (for*/list ([st (hash-ref c 'steps)] [u (hash-ref st 'uses)] #:unless (regexp-match? #rx"^no " u)) u)
                                       (for/list ([st (hash-ref c 'steps)] #:when (hash-ref st 'add #f)) (hash-ref st 'add))))))
  (define world-atoms (append (lib-facts L) option-facts
                              (for/list ([f facts] #:when (eq? (cdr (hash-ref (lib-preds L) (car (base-atom f)))) 'world)) (base-atom f))))
  (define (world-holds? conds b)   ; every condition matches some world atom, extending the bindings
    (let loop ([cs conds] [b b])
      (or (null? cs)
          (for/or ([w world-atoms]) (let ([b2 (unify (car cs) w b)]) (and b2 (loop (cdr cs) b2)))))))
  (define (conflicts-of c)
    (remove-duplicates
     (for*/list ([ap approvals] [cf (lib-conflicts L)]
                 [b (in-value (unify (car cf) (hash-ref ap 'atom) (hasheq)))] #:when b
                 [u (used-atoms c)]
                 [b2 (in-value (unify (cadr cf) u b))] #:when b2
                 #:when (world-holds? (caddr cf) b2))
       (format "~a conflicts with the approval \"~a\"" (atom->string u) (hash-ref ap 'words)))))
  (set! chains (for/list ([c chains]) (hash-set c 'conflicts (conflicts-of c))))
  ;; the binding statement: the latest by turn (by order when turns are missing). A chain whose choice it does not
  ;; allow contradicts what the person said, fails, and is excluded from the prediction.
  (define binding
    (and (pair? targets)
         (argmax (lambda (t) (+ (* 1000 (let ([n (hash-ref t 'turn)]) (if (number? n) n 0))) (hash-ref t 'order))) targets)))
  (define (agrees? c) (and (null? (hash-ref c 'conflicts)) (or (not binding) (member (hash-ref c 'option) (hash-ref binding 'options)))))
  (set! chains (for/list ([c chains])
                 (hash-set c 'status (cond [(pair? (hash-ref c 'conflicts)) "conflicts with an approval"]
                                           [(agrees? c) "consistent"]
                                           [else "contradicts the statement"]))))
  (define policy (or (clause-value form 'answer-with) 'most-specific-chain))
  (unless (memq policy '(most-specific-chain all-chains)) (fail "answer-with must be most-specific-chain or all-chains"))
  ;; the prediction uses chains that assume no hypothesis either way, when there are any
  (define live (filter agrees? chains))
  (define firm (filter (lambda (c) (null? (hash-ref c 'assumes))) live))
  (define pool (if (null? firm) live firm))
  (define best (for/fold ([m -1]) ([c pool]) (max m (hash-ref c 'person_facts))))
  (define top (remove-duplicates (for/list ([c pool] #:when (= best (hash-ref c 'person_facts))) (hash-ref c 'option))))
  (define basis (if (null? firm) "chains that depend on a hypothesis" "chains that assume no hypothesis"))
  (define answer
    (cond [(eq? policy 'all-chains) (hasheq 'answer 'null 'note "all-chains: no single answer is chosen")]
          [(null? chains) (hasheq 'answer 'null 'note "no chain reaches any option")]
          [(null? live) (hasheq 'answer 'null 'note (format "no chain agrees with the person's statement: ~a" (hash-ref binding 'words)))]
          [(= 1 (length top)) (hasheq 'answer (car top) 'note (format "among ~a, the one using the most facts about the person (~a)" basis best))]
          [else (hasheq 'answer 'null 'note (format "tie among ~a: chains using ~a person facts reach ~a" basis best (string-join top ", ")))]))
  ;; every rule that could not fire because something about the person is unknown, and what it needed
  (define blocked-rules
    (for/list ([r (lib-rules L)] #:when (hash-ref blocks-all (rule-name r) #f))
      (hasheq 'rule (symbol->string (rule-name r))
              'action (if (for/or ([a (rule-actions r)]) (eq? (car a) 'choose)) "choose" "add")
              'needs (sort (map atom->string (set->list (hash-ref blocks-all (rule-name r)))) string<?))))
  (hasheq 'status "ok" 'decision (symbol->string (cadr form)) 'library (symbol->string (lib-name L))
          'options (map symbol->string option-names)
          'hypotheses (for/list ([h hyps]) (hasheq 'fact (atom->string (base-atom h)) 'other_reading (base-hypothesis h)))
          'chains chains
          'derivations all-derivations
          'eliminations (sort (for/list ([(ch subs) found-out]) (hash-set ch 'assumes (assumptions subs)))
                              (lambda (a b) (string<? (hash-ref a 'option) (hash-ref b 'option))))
          'reachable (for/list ([o option-names]) (hasheq 'option (symbol->string o) 'chains (count (lambda (c) (equal? (hash-ref c 'option) (symbol->string o))) chains)))
          'blocked_rules blocked-rules
          'prediction (hash-set answer 'policy (symbol->string policy))
          'approvals (for/list ([ap approvals]) (hash-set ap 'atom (atom->string (hash-ref ap 'atom))))
          'binding_statement (if binding (hash-remove (hash-remove binding 'order) 'options) 'null)
          'consistent_chains (length live)
          'targets (for/list ([t targets])
                     (hash-remove (hash-remove (hash-set t 'reproduced_by (count (lambda (c) (member (hash-ref c 'option) (hash-ref t 'options))) chains)) 'order) 'options))))
