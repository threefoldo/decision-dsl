#lang racket/base
;; functional-v0.6: observations, concepts and rules (design/functional-v0.6/DESIGN.md, Norman's "Concept and Reasoning
;; Rule Discovery Architecture"). Built on the v0.5 search: chains, statements as constraints, the strongest chains.
;; New in v0.6:
;;   - (define-concept NAME (?param ...) (level N) (says "...") (source "...") CONDITION ... [(value ?v)])
;;     an executable function over observations and other concepts. It concludes (NAME param ... [value]); its value
;;     is boolean (no value), categorical or numeric. A body (or (and ...) (and ...)) gives one definition per branch.
;;   - the primitive vocabulary (paste §8), usable in concepts and rules:
;;       selection   (exists P) (match P) (filter P) (select P) = P;  (forall P Q);  (count P ?n)
;;       comparison  (equal X Y) (greater-than X Y) (less-than X Y) (compare X Y ?sign) (difference X Y ?d)
;;       time        (at P ?t)  binds the turn P was first said;  (before ?t1 ?t2) (after ?t1 ?t2) (during ?t1 ?t2)
;;       relation    (supports ?o ?g) = (serves ?o ?g);  (satisfies ?g ?q) = (has-property ?g ?q);
;;                   (violates ?g ?q) = no (has-property ?g ?q);  (conflicts A B): a declared conflict holds
;;       logic       (and ...) (or ...) (not P) = (no P)
;;       aggregation (sum P ?v ?s) (max P ?v ?m) (min P ?v ?m) (weighted-sum P ?v ?w ?s) (aggregate P ?v ?s) = sum;
;;                   (threshold X LIMIT): X >= LIMIT
;;   - observation kinds goal, relation, action, besides event, state, belief, preference, habit, bias.
;; Statements (2026-09-30): statements of four kinds, choice (with who made it), reason, judgment and claim (see parse-program).
;; Because-links (Norman, 2026-09-30, on 18704: "At least one event missing in the program: 'cancelled the monthly
;;   donation', 'because having a baby'"): an item may carry (because ATOM ...), the causes the person gives for it in
;;   their own words ("I cancelled it ... since I just had a baby"). Each cause must itself be an item of the program.
;;   No rule reads a because-link yet; the output lists them (`reasons`) and each chain's facts show them.
;; Kinds (2026-09-30): a program writes case knowledge by kind — (events (event ...)) (states (state ...)) (beliefs (belief ...))
;;   (preferences (preference ...)) (habits (habit ...)) (biases (bias ...)) — and statements as (choice ...) and
;;   (approval ...). World facts particular to a decision go in (world ATOM ...). See parse-program.
;; New in v0.4 (Norman, 2026-09-29: no "reason for / reason against"; the search finds logical chains, competing
;; chains may stand, and the statement then Claude settles between them):
;;   - the condition (all-others ?o PRED) holds for an option ?o when every other option satisfies (PRED option),
;;     so a library can say "the person will take none of the others" without a weighing layer;
;;   - hypothesis facts citing the same evidence with the same predicate are one reading: held or not together.
;; Design: design/functional-v0.1/NOTE.md, design/functional-v0.2/ and design/functional-v0.3/DESIGN.md.
;; New in v0.2: the output lists distinct paths, not every derivation (see `distinct paths` below).
;; New in v0.3 (review of pilot 02: one fact chose the option, and nothing chose the amount):
;;   - a fact may carry (turn N), the turn of the words it rests on;
;;   - the condition (later A B) holds when A was last supported at a later turn than B. A derived atom's turn is
;;     the latest turn of any fact in any of its derivations: when the person last came to it;
;;   - each chain names the options the same facts also reach (`open_with`; v0.4: the same facts and assumptions). When that is
;;     not empty, the rules left the choice open between them, and only the statement settled it.
;;
;; A library declares predicates (each with an arity and a kind), general facts, constants and rules.
;;   kind person  : evidence about the people in the decision. Open world: no matching fact means UNKNOWN,
;;                  which blocks the condition and names what is needed. A fact may be stated false.
;;   kind world   : the options, their properties, and general knowledge. Closed world.
;;   kind derived : only rules add these. Closed world. A program may not state them.
;; A rule:  (rule NAME (says "...") (source "...") (when CONDITION ...) (then ACTION ...))
;;   CONDITION : (PRED ARG ...) | (no (PRED ARG ...)) | (only-remaining ?o) | (all-others ?o PRED)
;;               | (later (PRED ARG ...) (PRED ARG ...))
;;   ACTION    : (add (PRED ARG ...)) with PRED derived | (choose ?o)
;; A program:
;;   (decision NAME (uses LIB) (asks "...")
;;     (options (OPT (PROP VALUE) ...) ...)          ; or from the library; each becomes (option OPT) and (PROP OPT VALUE)
;;     (world (PRED ARG ...) ...)                   ; world facts particular to this decision
;;     (events (event (PRED ARG ...) (words "...") (evidence ID) (turn N)) ...)
;;     (states (state ...)) (beliefs (belief ...)) (preferences (preference ...)) (habits (habit ...)) (biases (bias ...))
;;           each item's kind is its predicate's category; (KIND (not (PRED ...)) ...) states it false. An item with
;;           (hypothesis "the other reading") is an assumption: the search runs with and without it, and every chain
;;           says which hypotheses it assumes. An event happened, so it takes (alternative (PRED ...)) instead.
;;           (because (PRED ...) ...) names the causes the person gives for the item; each is an item too.
;;     (statements (choice OPTION [(by WHO)] ...) (reason (for E) (says "...") ...) (judgment (PRED ...) ...) (claim (says "...") ...))
;;           never visible to rules. OPTION may be (one-of O1 O2 ...), for "I will donate" with no amount. A chain
;;           whose choice contradicts the binding choice (the latest by turn) fails (Norman, 2026-09-28).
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
  (hash 'option '(1 . world) 'kind-of '(2 . world) 'only-remaining '(1 . builtin) 'all-others '(2 . builtin)))

(struct lib (name preds consts facts rules cats conflicts options concepts sorts) #:transparent)
(define CATEGORIES '(event state belief preference habit bias goal relation action))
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
  ;; v0.6: concepts. Each declares its own derived predicate, and is compiled to one rule per definition branch.
  (define concept-forms (clauses form 'define-concept))
  (define preds+ (for/fold ([h preds]) ([c concept-forms])
                   (define name (cadr c)) (define params (caddr c))
                   (unless (and (symbol? name) (list? params) (andmap var? params)) (fail "define-concept must be (define-concept NAME (?param ...) ...): ~s" c))
                   (when (hash-ref h name #f) (fail "concept ~a: the name is already declared" name))
                   (hash-set h name (cons (+ (length params) (if (clause c 'value) 1 0)) 'derived))))
  (define concept-levels (for/fold ([h (if parent (lib-concepts parent) (hash))]) ([c concept-forms])
                           (hash-set h (cadr c) (or (clause-value c 'level) 1))))
  (define concept-rules
    (append* (for/list ([c concept-forms])
               (define name (cadr c)) (define params (caddr c))
               (define meta '(level says source value elsewhere))
               (define body (for/list ([x (cdddr c)] #:unless (and (pair? x) (memq (car x) meta))) x))
               (define value (clause-value c 'value))
               (define head (cons name (append params (if value (list value) '()))))
               (define branches (if (and (= 1 (length body)) (pair? (car body)) (eq? (caar body) 'or)) (cdar body) (list (cons 'and body))))
               (for/list ([br branches] [i (in-naturals)])
                 (parse-rule `(rule ,name (says ,(or (clause-value c 'says) "")) (source ,(or (clause-value c 'source) "concept"))
                                    (when ,@(if (and (pair? br) (eq? (car br) 'and)) (cdr br) (list br)))
                                    (then (add ,head)))
                             preds+ consts)))))
  (define rules0 (for/list ([r (clauses form 'rule)]) (parse-rule r preds+ consts)))
  ;; v0.6 argument types (2026-10-02): (predicate NAME N KIND ... (args SORT ...)). A variable used at two positions of
  ;; different sorts makes a rule meaningless ("moved by a need" cannot stand in for "requires a property"), so the
  ;; library is rejected. A concept's argument sorts are taken from how its body uses them.
  (define sorts0
    (for/fold ([h (if parent (lib-sorts parent) (hash 'option '(option) 'kind-of '(goal goal)))]) ([p (clauses form 'predicate)] #:when (clause p 'args))
      (define a (cdr (clause p 'args)))
      (unless (= (length a) (caddr p)) (fail "predicate ~a: (args ...) names ~a sorts for ~a arguments" (cadr p) (length a) (caddr p)))
      (hash-set h (cadr p) a)))
  (define (var-sorts conds acts sorts where)
    (define seen (make-hasheq))
    (define (note atom)
      (when (and (pair? atom) (symbol? (car atom)))
        (define ss (hash-ref sorts (car atom) #f))
        (when ss
          (for ([x (cdr atom)] [srt ss] #:when (var? x))
            (define old (hash-ref seen x #f))
            (when (and old (not (eq? old srt)))
              (fail "~a: variable ~a is a ~a in one place and a ~a in another (~s)" where x old srt atom))
            (hash-set! seen x srt)))))
    (for ([c (append conds acts)])
      (cond [(not (pair? c)) (void)]
            [(memq (car c) '(no add)) (note (cadr c))]
            [(memq (car c) '(at count sum max min weighted-sum)) (note (cadr c))]
            [(memq (car c) '(forall conflicts later)) (note (cadr c)) (note (caddr c))]
            [else (note c)]))
    seen)
  (define sorts
    (for/fold ([h sorts0]) ([r concept-rules])
      (define seen (var-sorts (rule-conds r) '() h (format "concept ~a" (rule-name r))))
      (define head (cadr (car (rule-actions r))))
      (if (hash-ref h (car head) #f) h
          (hash-set h (car head) (for/list ([x (cdr head)]) (if (var? x) (hash-ref seen x 'topic) 'topic))))))
  (for ([r (append concept-rules rules0)])
    (var-sorts (rule-conds r) (rule-actions r) sorts (format "rule ~a" (rule-name r))))
  (define rules (append (if parent (lib-rules parent) '()) concept-rules rules0))
  ;; statements are never read by rules (a statement is not a fact). v0.6: a concept may read a judgment (the design:
  ;; concepts are functions over observations, and a judgment is an observation); the choice is never an atom at all.
  (for* ([r rules] #:unless (hash-ref concept-levels (rule-name r) #f) [c (rule-conds r)])
    (define a (if (eq? (car c) 'no) (cadr c) c))
    (when (and (pair? a) (eq? (cdr (hash-ref preds+ (car a) '(0 . none))) 'statement))
      (fail "rule ~a reads ~a, a statement; statements constrain chains and are never read by rules" (rule-name r) (car a))))
  ;; (conflicts STATEMENT-ATOM ATOM): a chain using ATOM contradicts the statement, and fails
  (define conflicts
    (for/list ([c (clauses form 'conflicts)])
      (unless (memv (length c) '(3 4)) (fail "conflicts must be (conflicts (STATEMENT ...) (PRED ...) [(when WORLD-ATOM ...)]): ~s" c))
      (check-atom (cadr c) preds+ "conflicts") (check-atom (caddr c) preds+ "conflicts")
      (unless (eq? (cdr (hash-ref preds+ (car (cadr c)))) 'statement) (fail "conflicts: the first atom must be a statement: ~s" c))
      (define conds (if (= (length c) 4) (cdr (cadddr c)) '()))
      (for ([w conds]) (check-atom w preds+ "conflicts (when ...)")
        (unless (eq? (cdr (hash-ref preds+ (car w))) 'world) (fail "conflicts: (when ...) may test only world facts: ~s" c)))
      (list (cadr c) (caddr c) conds)))
  (define options (let ([o (clause form 'options)]) (if o (cdr o) (if parent (lib-options parent) '()))))
  (lib (cadr form) preds+ consts all-facts (stratify rules preds+) cats (append (if parent (lib-conflicts parent) '()) conflicts) options concept-levels sorts))

(define (check-atom a preds where)
  (unless (and (pair? a) (symbol? (car a))) (fail "~a: expected (PREDICATE ARG ...), got ~s" where a))
  (define d (hash-ref preds (car a) #f))
  (unless d (fail "~a: predicate ~a is not declared in the library" where (car a)))
  (unless (= (car d) (length (cdr a))) (fail "~a: ~a takes ~a argument(s), got ~s" where (car a) (car d) a)))

;; v0.6: primitive aliases (paste §8) rewritten to the core conditions
(define (normalize-conds conds)
  (append*
   (for/list ([c conds])
     (cond [(not (pair? c)) (list c)]
           [(memq (car c) '(exists match filter select)) (normalize-conds (cdr c))]
           [(eq? (car c) 'and) (normalize-conds (cdr c))]
           [(eq? (car c) 'not) (list (cons 'no (cdr c)))]
           [(eq? (car c) 'supports) (list (cons 'serves (cdr c)))]
           [(eq? (car c) 'satisfies) (list (cons 'has-property (cdr c)))]
           [(eq? (car c) 'violates) (list (list 'no (cons 'has-property (cdr c))))]
           [(eq? (car c) 'aggregate) (list (cons 'sum (cdr c)))]
           [else (list c)]))))
(define TESTS '(before after during equal greater-than less-than threshold))
(define AGGREGATES '(count sum max min weighted-sum))

(define (parse-rule r preds consts)
  (define name (and (pair? (cdr r)) (cadr r)))
  (unless (symbol? name) (fail "rule without a name: ~s" r))
  (define says (clause-value r 'says)) (define source (clause-value r 'source))
  (unless (string? says) (fail "rule ~a has no (says \"...\")" name))
  (unless (string? source) (fail "rule ~a has no (source \"...\")" name))
  (define conds (normalize-conds (let ([c (clause r 'when)]) (if c (cdr c) (fail "rule ~a has no (when ...)" name)))))
  (define acts (let ([c (clause r 'then)]) (if (and c (pair? (cdr c))) (cdr c) (fail "rule ~a has no (then ...)" name))))
  (define where (format "rule ~a" name))
  (define (check-args a)   ; every argument is a variable, a declared constant, a string or a number
    (for ([x (cdr a)] #:unless (or (var? x) (string? x) (number? x) (set-member? consts x)))
      (fail "~a: ~a is neither a variable nor a declared constant (in ~s)" where x a)))
  ;; conditions, left to right, tracking which variables are bound
  (define bound
    (for/fold ([bound (seteq)]) ([c conds])
      (define (need-bound xs) (for ([x xs] #:when (and (var? x) (not (set-member? bound x))))
                                (fail "~a: variable ~a in ~s must be bound by an earlier condition" where x c)))
      (define (pattern-vars a) (for/list ([x (cdr a)] #:when (var? x)) x))
      (cond
        [(and (pair? c) (memq (car c) TESTS))
         (unless (= (length c) 3) (fail "~a: (~a X Y) takes two arguments: ~s" where (car c) c))
         (need-bound (cdr c)) bound]
        [(and (pair? c) (memq (car c) '(difference compare)))
         (unless (and (= (length c) 4) (var? (cadddr c))) (fail "~a: (~a X Y ?result): ~s" where (car c) c))
         (need-bound (list (cadr c) (caddr c))) (set-add bound (cadddr c))]
        [(and (pair? c) (eq? (car c) 'at))
         (unless (and (= (length c) 3) (var? (caddr c))) (fail "~a: (at (PRED ...) ?turn): ~s" where c))
         (check-atom (cadr c) preds where) (check-args (cadr c))
         (set-add (for/fold ([b bound]) ([x (pattern-vars (cadr c))]) (set-add b x)) (caddr c))]
        [(and (pair? c) (memq (car c) AGGREGATES))
         (define n (if (eq? (car c) 'count) 3 (if (eq? (car c) 'weighted-sum) 5 4)))
         (unless (and (= (length c) n) (var? (last c))) (fail "~a: wrong form for ~a: ~s" where (car c) c))
         (check-atom (cadr c) preds where) (check-args (cadr c))
         (set-add bound (last c))]
        [(and (pair? c) (eq? (car c) 'forall))
         (unless (= (length c) 3) (fail "~a: (forall (P ...) (Q ...)): ~s" where c))
         (check-atom (cadr c) preds where) (check-atom (caddr c) preds where) bound]
        [(and (pair? c) (eq? (car c) 'conflicts))
         (unless (= (length c) 3) (fail "~a: (conflicts (A ...) (B ...)): ~s" where c))
         (check-atom (cadr c) preds where) (check-atom (caddr c) preds where)
         (need-bound (append (pattern-vars (cadr c)) (pattern-vars (caddr c)))) bound]
        [(and (pair? c) (eq? (car c) 'all-others))
         ;; v0.4: (all-others ?o PRED), PRED a one-place derived or world predicate
         (unless (and (= (length c) 3) (symbol? (caddr c)) (not (var? (caddr c)))) (fail "~a: (all-others ?o PRED) names one predicate: ~s" where c))
         (define d (hash-ref preds (caddr c) #f))
         (unless (and d (= 1 (car d)) (memq (cdr d) '(derived world))) (fail "~a: (all-others ...) needs a one-place derived or world predicate: ~s" where c))
         (if (var? (cadr c)) (set-add bound (cadr c)) bound)]
        [(and (pair? c) (eq? (car c) 'later))
         ;; v0.3: (later A B) compares when A and B were last supported; both must be bound already
         (unless (= (length c) 3) (fail "~a: (later ...) takes two patterns: ~s" where c))
         (for ([a (cdr c)])
           (check-atom a preds where) (check-args a)
           (unless (memq (cdr (hash-ref preds (car a))) '(derived person)) (fail "~a: (later ...) compares derived or person atoms: ~s" where c))
           (for ([x (cdr a)] #:when (and (var? x) (not (set-member? bound x))))
             (fail "~a: variable ~a in ~s must be bound by an earlier condition" where x c)))
         bound]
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
;; predicate it tests with (no ...), only-remaining (which reads ruled-out) or later (which reads both of its atoms
;; complete). Choice rules come last.
(define (stratify rules preds)
  (define (reads r) (append* (for/list ([c (rule-conds r)])
                      (cond [(eq? (car c) 'no) (list (cons (car (cadr c)) #t))]
                            [(eq? (car c) 'only-remaining) (list (cons 'ruled-out #t))]
                            [(eq? (car c) 'later) (list (cons (car (cadr c)) #t) (cons (car (caddr c)) #t))]
                            [(eq? (car c) 'all-others) (list (cons (caddr c) #t))]
                            [(memq (car c) AGGREGATES) (list (cons (car (cadr c)) #t))]
                            [(eq? (car c) 'forall) (list (cons (car (cadr c)) #t) (cons (car (caddr c)) #t))]
                            [(eq? (car c) 'at) (list (cons (car (cadr c)) #f))]
                            [(memq (car c) (append TESTS '(difference compare conflicts))) '()]
                            [else (list (cons (car c) #f))]))))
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

(struct base (atom truth words evidence hypothesis alternative turn) #:transparent)

(define PROGRAM-CLAUSES '(uses asks options world events states beliefs preferences habits biases goals relations actions statements answer-with))
;; v0.5: case knowledge is written in sections, one per kind, and each item names its kind (Norman, 2026-09-30:
;; "The extraction still contains only category, 'fact', that make further operations difficult"). The kind of an item
;; must be its predicate's category, so an operation can select or change one kind (every event is fixed; a
;; preference may be changed) without reading labels.
(define KIND-SECTIONS '((events . event) (states . state) (beliefs . belief) (preferences . preference) (habits . habit) (biases . bias) (goals . goal) (relations . relation) (actions . action)))

(define (parse-program form L)
  (define preds (lib-preds L))
  ;; a program holds case knowledge and statements only: a (rule ...), or the v0.4 (facts ...) and (targets ...), is
  ;; rejected, not ignored
  (for ([c (cddr form)])
    (unless (and (pair? c) (memq (car c) PROGRAM-CLAUSES))
      (fail "a program may contain only ~a; rules belong in the shared library~a: ~s"
            (string-join (map symbol->string PROGRAM-CLAUSES) ", ")
            (if (and (pair? c) (memq (car c) '(facts targets))) "; since v0.5, facts are written by kind (events, states, beliefs, preferences, habits, biases) and the choice as (statements (choice ...))" "")
            (if (pair? c) (car c) c))))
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
  ;; (world ATOM ...): world facts particular to this decision (closed world)
  (define world
    (for*/list ([w (clauses form 'world)] [a (cdr w)])
      (check-atom a preds "world")
      (unless (eq? (cdr (hash-ref preds (car a))) 'world) (fail "(world ...) holds world facts only: ~s" a))
      (base a #t #f "world" #f #f 0)))
  (define because-of (make-hash))   ; item atom -> the causes the person gives for it
  (define (item kind f)
    (unless (and (pair? f) (eq? (car f) kind) (pair? (cdr f))) (fail "~a: expected (~a (PRED ARG ...) (words ...) (evidence ...) (turn N)): ~s" kind kind f))
    (define-values (atom truth) (if (and (pair? (cadr f)) (eq? (car (cadr f)) 'not)) (values (cadr (cadr f)) #f) (values (cadr f) #t)))
    (check-atom atom preds (format "~a" kind))
    (define pk (cdr (hash-ref preds (car atom))))
    (when (eq? pk 'derived) (fail "~a ~s: ~a is derived; only rules may conclude it" kind atom (car atom)))
    (when (eq? pk 'statement) (fail "~a ~s: ~a is a statement; it goes in (statements ...), never among the case knowledge" kind atom (car atom)))
    (when (eq? pk 'world) (fail "~a ~s: ~a is a world predicate; it goes in (world ...)" kind atom (car atom)))
    (define cat (hash-ref (lib-cats L) (car atom) #f))
    (unless (eq? cat kind) (fail "(~a ~s): ~a is a~a, so it is written (~a ...)" kind atom (car atom) (if cat (format " ~a" cat) " person predicate with no category") (or cat "?")))
    (define words (clause-value f 'words))
    (unless (string? words) (fail "~a ~s needs (words \"...\")" kind atom))
    (define hyp (clause-value f 'hypothesis))
    (when (and hyp (not (string? hyp))) (fail "~a ~s: (hypothesis \"...\") names the other reading" kind atom))
    ;; v0.2: an alternative reading of the same words; the search runs with one reading or the other, never neither
    (define alt (clause-value f 'alternative))
    (when alt (check-atom alt preds "alternative")
      (unless (eq? (hash-ref (lib-cats L) (car alt) #f) kind) (fail "~a ~s: the alternative must be of the same kind" kind atom)))
    (when (and alt (not hyp)) (fail "~a ~s: an (alternative ...) needs (hypothesis \"...\") saying why the words admit it" kind atom))
    (when (and hyp (not alt) (eq? kind 'event))
      (fail "event ~s: an event happened and cannot be a hypothesis; if its reading is uncertain, give the other reading as (alternative (PRED ...))" atom))
    (define turn (clause-value f 'turn))
    (when (and turn (not (exact-nonnegative-integer? turn))) (fail "~a ~s: (turn N) must be a number" kind atom))
    (define because (let ([c (clause f 'because)]) (if c (cdr c) '())))
    (for ([a because]) (check-atom a preds (format "~a ~s: because" kind atom)))
    (when (pair? because) (hash-set! because-of atom (append (hash-ref because-of atom '()) because)))
    (base atom truth words (clause-value f 'evidence) hyp alt (or turn 0)))
  (define facts
    (append world
            (for*/list ([ks KIND-SECTIONS] [sec (clauses form (car ks))] [f (cdr sec)]) (item (cdr ks) f))))
  ;; statements (Norman, 2026-09-30: "both are statements, not rules ... suspection is also a kind of statement,
  ;; that's the reason not to donate"): a participant's own declaration about this decision, taken as said. Four kinds:
  ;;   (choice OPTION [(by WHO)] ...)       what WHO (default person) will do. Only the person's choices bind the chains.
  ;;   (reason (for EVIDENCE) (PRED ...) ...)   a ground the speaker gives for the choice stated at EVIDENCE, in the
  ;;                                         library's terms: the item is added to the case knowledge (its predicate's
  ;;                                         kind), so rules read it, and a chain through it is through a stated reason.
  ;;   (judgment (PRED ...) ...)            of this recipient or gift; PRED is a statement predicate. A chain resting
  ;;                                         on an atom that conflicts with it fails (library `conflicts`).
  ;;   (claim (PRED ...) [(by WHO)] ...)    a statement of fact the decision rests on, in the library's terms; the item
  ;;                                         is added to the case knowledge, so rules read it.
  ;; Norman, 2026-09-30: "Anything in the program should contribute to the reasoning/searching": reasons and claims are
  ;; items the search uses, not text. A choice binds; a judgment constrains; neither is read by a rule.
  (define stmts (append* (map cdr (clauses form 'statements))))
  (for ([s stmts])
    (unless (and (pair? s) (memq (car s) '(choice reason judgment claim)) (pair? (cdr s)))
      (fail "a statement is (choice OPTION ...), (reason (for E) (PRED ...) ...), (judgment (PRED ...) ...) or (claim (PRED ...) ...)~a: ~s"
            (if (and (pair? s) (eq? (car s) 'approval)) "; an approval is now written (judgment ...)" "") s)))
  (define (said s) (hasheq 'words (or (clause-value s 'words) "") 'evidence (format "~a" (or (clause-value s 'evidence) ""))
                           'turn (let ([t (clause-value s 'turn)]) (if (exact-nonnegative-integer? t) t 'null))
                           'by (format "~a" (or (clause-value s 'by) 'person))))
  (define choices
    (for/list ([t (filter (lambda (s) (eq? (car s) 'choice)) stmts)] [i (in-naturals)])
      (define named (if (and (pair? (cadr t)) (eq? (car (cadr t)) 'one-of)) (cdr (cadr t)) (list (cadr t))))
      (for ([o named]) (unless (memq o (map car options)) (fail "a choice must name options: ~s" t)))
      (define turn (clause-value t 'turn))
      (when (and turn (not (exact-nonnegative-integer? turn))) (fail "choice (turn N) must be a number: ~s" t))
      (hash-set* (said t) 'option (string-join (map symbol->string named) " or ") 'options (map symbol->string named) 'order i)))
  (define targets (filter (lambda (c) (equal? (hash-ref c 'by) "person")) choices))
  (define approvals   ; judgments: they constrain what a chain may rest on
    (for/list ([s (filter (lambda (s) (eq? (car s) 'judgment)) stmts)])
      (check-atom (cadr s) preds "judgment")
      (unless (eq? (cdr (hash-ref preds (car (cadr s)))) 'statement) (fail "judgment ~s: ~a is not declared a statement" s (car (cadr s))))
      (hash-set (said s) 'atom (cadr s))))
  ;; the item a reason or claim states: a person-predicate atom among the statement's parts
  (define (stated-atom s what)
    (define a (for/first ([x (cdr s)] #:when (and (pair? x) (symbol? (car x)) (hash-ref preds (car x) #f))) x))
    (unless a (fail "~a ~s: it states an item in the library's terms, (PRED ...)" what s))
    (check-atom a preds what)
    (unless (eq? (cdr (hash-ref preds (car a))) 'person) (fail "~a ~s: ~a is not a person predicate" what s (car a)))
    a)
  (define (as-fact s a)
    (define t (clause-value s 'turn))
    (base a #t (or (clause-value s 'words) "") (clause-value s 'evidence) #f #f (if (exact-nonnegative-integer? t) t 0)))
  (define reasons0
    (for/list ([s (filter (lambda (s) (eq? (car s) 'reason)) stmts)])
      (define for-e (clause-value s 'for))
      (unless (and for-e (for/or ([c choices]) (equal? (hash-ref c 'evidence) (format "~a" for-e))))
        (fail "reason ~s: (for E) must name the evidence of a choice in the statements" s))
      (define a (stated-atom s "reason"))
      (hash-set* (said s) 'for (format "~a" for-e) 'atom a 'fact (as-fact s a))))
  (define claims0
    (for/list ([s (filter (lambda (s) (eq? (car s) 'claim)) stmts)])
      (define a (stated-atom s "claim"))
      (hash-set* (said s) 'atom a 'fact (as-fact s a))))
  (define judgment-facts   ; v0.6: judgments are observations concepts may read
    (for/list ([s (filter (lambda (s) (eq? (car s) 'judgment)) stmts)])
      (define t (clause-value s 'turn))
      (base (cadr s) #t (or (clause-value s 'words) "") (clause-value s 'evidence) #f #f (if (exact-nonnegative-integer? t) t 0))))
  (define all-facts (append facts (map (lambda (x) (hash-ref x 'fact)) (append reasons0 claims0)) judgment-facts))
  (define (shown x) (hash-remove (hash-set x 'atom (atom->string (hash-ref x 'atom))) 'fact))
  (define reasons (map shown reasons0))
  (define claims (map shown claims0))
  (define reason-atoms (map (lambda (x) (hash-ref x 'atom)) reasons0))
  (define said-statements (hasheq 'choices choices 'reasons reasons 'claims claims 'reason-atoms reason-atoms 'reasons-for (for/list ([r reasons0]) (cons (hash-ref r 'for) (hash-ref r 'atom)))))
  ;; a cause must be recorded as an item of its own, so that it has words, a turn and a kind
  (for* ([(a bs) because-of] [b bs])
    (unless (for/or ([f all-facts]) (equal? (base-atom f) b))
      (fail "~s (because ~s): the cause must also be an item of the program, with its own words" a b)))
  (values options option-facts all-facts targets approvals because-of said-statements))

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
(struct firing (rule b premises action) #:transparent)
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
          [(eq? (car c) 'all-others)
           (append* (for/list ([o options])
                      (define b2 (unify (list 'all-others (cadr c)) (list 'all-others o) b))
                      (define others (remove o options))
                      (if (and b2 (pair? others) (for/and ([x others]) (hash-ref true-facts (list (caddr c) x) #f)))
                          (match-conds rest b2 (append (reverse (for/list ([x others]) (list (caddr c) x))) premises) S preds options)
                          '())))]
          ;; ---- v0.6 primitives
          [(memq (car c) TESTS)
           (define x (walk (cadr c) b)) (define y (walk (caddr c) b))
           (define holds
             (and (number? x) (number? y)
                  (case (car c)
                    [(before less-than) (< x y)] [(after greater-than) (> x y)] [(during equal) (= x y)] [(threshold) (>= x y)])))
           (if holds (match-conds rest b (cons (list 'test (format "~a ~a ~a" (car c) x y)) premises) S preds options) '())]
          [(memq (car c) '(difference compare))
           (define x (walk (cadr c) b)) (define y (walk (caddr c) b))
           (if (and (number? x) (number? y))
               (let* ([v (if (eq? (car c) 'difference) (- x y) (cond [(> x y) 1] [(< x y) -1] [else 0]))]
                      [b2 (unify (list 'r (cadddr c)) (list 'r v) b)])
                 (if b2 (match-conds rest b2 (cons (list 'test (format "~a ~a ~a = ~a" (car c) x y v)) premises) S preds options) '()))
               '())]
          [(eq? (car c) 'at)
           ;; bind the turn at which the matching item was first said
           (append* (for/list ([r (match-conds (list (cadr c)) b '() S preds options)] #:when (ok? r))
                      (define a (subst (cadr c) (ok-b r)))
                      (define t (or (turn-of a true-facts) 0))
                      (define b2 (unify (list 'r (caddr c)) (list 'r t) (ok-b r)))
                      (if b2 (match-conds rest b2 (append (reverse (ok-premises r)) premises) S preds options) '())))]
          [(memq (car c) AGGREGATES)
           (define found (remove-duplicates
                          (for/list ([r (match-conds (list (cadr c)) b '() S preds options)] #:when (ok? r))
                            (cons (subst (cadr c) (ok-b r)) (ok-b r)))
                          #:key car))
           (define (val r x) (let ([v (walk x (cdr r))]) (if (number? v) v 0)))
           (define v
             (case (car c)
               [(count) (length found)]
               [(sum) (for/sum ([r found]) (val r (caddr c)))]
               [(max) (if (null? found) #f (apply max (map (lambda (r) (val r (caddr c))) found)))]
               [(min) (if (null? found) #f (apply min (map (lambda (r) (val r (caddr c))) found)))]
               [(weighted-sum) (for/sum ([r found]) (* (val r (caddr c)) (val r (cadddr c))))]))
           (define b2 (and v (unify (list 'r (last c)) (list 'r v) b)))
           (if b2
               (match-conds rest b2 (append (reverse (map car found)) (cons (list 'test (format "~a over ~a = ~a" (car c) (atom->string (subst (cadr c) b)) v)) premises)) S preds options)
               '())]
          [(eq? (car c) 'forall)
           (define all-hold
             (for/and ([r (match-conds (list (cadr c)) b '() S preds options)] #:when (ok? r))
               (for/or ([r2 (match-conds (list (caddr c)) (ok-b r) '() S preds options)]) (ok? r2))))
           (if all-hold (match-conds rest b (cons (list 'test (format "forall ~a: ~a" (atom->string (subst (cadr c) b)) (atom->string (subst (caddr c) b)))) premises) S preds options) '())]
          [(eq? (car c) 'conflicts)
           (define a (subst (cadr c) b)) (define z (subst (caddr c) b))
           (define holds (for/or ([cf (current-conflicts)])
                           (define b1 (unify (car cf) a (hasheq)))
                           (and b1 (unify (cadr cf) z b1) #t)))
           (if holds (match-conds rest b (cons (list 'test (format "conflicts ~a ~a" (atom->string a) (atom->string z))) premises) S preds options) '())]
          [(eq? (car c) 'later)
           (define a (subst (cadr c) b)) (define z (subst (caddr c) b))
           (define ta (turn-of a true-facts)) (define tz (turn-of z true-facts))
           (if (and ta tz (> ta tz))
               (match-conds rest b (cons (list 'later a ta z tz) premises) S preds options)
               '())]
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

;; v0.3: when an atom was last supported. A base fact's turn is its own (0 when unknown, and for world facts); a
;; derived atom's is the latest turn of any base fact under any of its derivations. #f when the atom does not hold.
(define current-turns (make-parameter (hash)))
(define current-conflicts (make-parameter '()))
(define current-cats (make-parameter (hash)))
(define current-because (make-parameter (hash)))
(define (turn-of atom true-facts)
  (let loop ([a atom] [seen '()])
    (define v (hash-ref true-facts a #f))
    (cond [(not v) #f]
          [(eq? v 'base) (hash-ref (current-turns) a 0)]
          [else (for*/fold ([m 0]) ([d v] #:unless (memq d seen) [p (firing-premises d)] #:unless (memq (car p) '(no later test)))
                  (max m (or (loop p (cons d seen)) 0)))])))

;; ------------------------------------------------------------------------------------------------ search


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
      (for/list ([p (firing-premises d)] #:unless (memq (car p) '(no later test)))
        (define v (hash-ref true-facts p 'base))
        (if (eq? v 'base) (list (list (list 'fact p)))
            (append* (for/list ([d2 v] #:unless (memq d2 seen)) (expand d2 (cons d2 seen)))))))
    (define combos (for/fold ([acc '(())]) ([alts parts]) (take-up-to (for*/list ([a acc] [x alts]) (append a x)) CAP)))
    (for/list ([c combos]) (append c (list (list 'fire d)))))
  (define (take-up-to l n) (if (> (length l) n) (take l n) l))
  (for/list ([c (expand d (list d))]) (remove-duplicates c)))

;; v0.3: a chain weighs its own reason. (later A B) passed when A's latest support anywhere came after B; within one
;; chain, A rests on one derivation, and that one must come after B too, or the chain does not hold. The note is
;; rewritten with the turn of the chain's own A.
(define (weigh-in-chain chain turns)
  (define adders (for/hash ([st chain] #:when (and (eq? (car st) 'fire) (eq? (car (firing-action (cadr st))) 'add)))
                   (values (cadr (firing-action (cadr st))) (cadr st))))
  (define (turn-in a seen)
    (define d (hash-ref adders a #f))
    (cond [(not d) (hash-ref turns a 0)]
          [(memq d seen) 0]
          [else (for/fold ([m 0]) ([p (firing-premises d)] #:unless (memq (car p) '(no later test))) (max m (turn-in p (cons d seen))))]))
  (let/ec return
    (for/list ([st chain])
      (define d (and (eq? (car st) 'fire) (cadr st)))
      (define note (and d (for/first ([p (firing-premises d)] #:when (eq? (car p) 'later)) p)))
      (cond [(not note) st]
            [else
             (define ta (turn-in (list-ref note 1) '()))
             (unless (> ta (list-ref note 4)) (return #f))
             (define new (list 'later (list-ref note 1) ta (list-ref note 3) (list-ref note 4)))
             (list 'fire (struct-copy firing d [premises (for/list ([p (firing-premises d)]) (if (eq? p note) new p))]))]))))

;; ------------------------------------------------------------------------------------------------ output

(define (atom->string a) (string-join (map (lambda (x) (format "~a" x)) a) " " #:before-first "(" #:after-last ")"))

(define (render-chain chain facts preds)
  ;; an item said at several turns is shown at the earliest: it held from then on (the others corroborate it)
  (define by-atom (for/fold ([h (hash)]) ([f facts])
                    (define old (hash-ref h (base-atom f) #f))
                    (if (and old (<= (base-turn old) (base-turn f)) (> (base-turn old) 0)) h (hash-set h (base-atom f) f))))
  (define used (for/list ([step chain] #:when (eq? (car step) 'fact)) (cadr step)))
  (define person-used (filter (lambda (a) (eq? (cdr (hash-ref preds (car a))) 'person)) used))
  (hasheq
   'steps (for/list ([step chain] #:when (eq? (car step) 'fire))
            (define d (cadr step))
            (hasheq 'rule (symbol->string (rule-name (firing-rule d)))
                    'says (rule-says (firing-rule d))
                    'uses (map (lambda (p) (case (car p)
                                             [(no) (string-append "no " (atom->string (cadr p)))]
                                             [(later) (format "later: ~a at turn ~a, after ~a at turn ~a" (atom->string (list-ref p 1)) (list-ref p 2) (atom->string (list-ref p 3)) (list-ref p 4))]
                                             [(test) (format "test: ~a" (cadr p))]
                                             [else (atom->string p)]))
                               (firing-premises d))
                    (car (firing-action d)) (if (eq? (car (firing-action d)) 'add) (atom->string (cadr (firing-action d))) (symbol->string (cadr (firing-action d))))))
   'facts (for/list ([a used])
            (define f (hash-ref by-atom a #f))
            (hasheq 'fact (atom->string a) 'kind (symbol->string (cdr (hash-ref preds (car a)))) 'turn (if f (base-turn f) 'null)
                    'category (let ([c (hash-ref (current-cats) (car a) #f)]) (if c (symbol->string c) 'null))
                    'because (map atom->string (hash-ref (current-because) a '()))
                    'words (if f (or (base-words f) "") "") 'evidence (if (and f (base-evidence f)) (format "~a" (base-evidence f)) "")))
   'person_facts (length (remove-duplicates person-used))))

(define MAX-HYPOTHESES 6)

(define (run-program form dir)
  (unless (and (pair? form) (eq? (car form) 'decision) (symbol? (cadr form))) (fail "expected (decision NAME ...)"))
  (define L (load-library (or (clause-value form 'uses) (fail "program has no (uses LIBRARY)")) dir))
  (define-values (options option-facts facts targets approvals because-of said-statements) (parse-program form L))
  (current-cats (lib-cats L))
  (current-because because-of)
  (define option-names (map car options))
  (define preds (lib-preds L))
  (define hyps (filter base-hypothesis facts))
  (define facts+alts (append facts (for/list ([f facts] #:when (base-alternative f)) (struct-copy base f [atom (base-alternative f)]))))
  ;; v0.4: hypothesis facts citing the same words with the same predicate are one reading, held or not together (one
  ;; sentence written once per option, because the predicate takes an option, is still one sentence)
  (define readings (group-by (lambda (h) (list (base-evidence h) (car (base-atom h)))) hyps))
  (when (> (length readings) MAX-HYPOTHESES) (fail "at most ~a hypotheses (readings) per program" MAX-HYPOTHESES))
  (define subsets (for/list ([mask (in-range (expt 2 (length readings)))])
                    (append* (for/list ([g readings] [i (in-naturals)] #:when (bitwise-bit-set? mask i)) g))))
  ;; run the search once per set of hypotheses held true; a chain's identity is its option and steps
  (define found (make-hash))   ; chain -> list of subsets it was found under
  (define chosen-in (make-hasheq)) ; subset -> the options some rule chose under it
  (define found-out (make-hash)) ; chain ruling an option out -> list of subsets
  (define blocks-all (make-hash))
  (for ([in subsets])
    (define fs (append (filter (lambda (f) (or (not (base-hypothesis f)) (memq f in))) facts)
                       (for/list ([f facts] #:when (and (base-hypothesis f) (base-alternative f) (not (memq f in))))
                         (struct-copy base f [atom (base-alternative f)] [hypothesis #f] [alternative #f]))))
    (define-values (true-facts choices blocks)
      (parameterize ([current-turns (for/fold ([h (hash)]) ([f fs] #:when (base-truth f))
                                      (define t (base-turn f))
                                      (hash-update h (base-atom f) (lambda (old) (if (and (> old 0) (or (= t 0) (< old t))) old t)) t))]
                     [current-conflicts (lib-conflicts L)])
        (search L option-names option-facts fs)))
    (define chosen (remove-duplicates (for/list ([d choices]) (cadr (firing-action d)))))
    (hash-set! chosen-in in chosen)
    (for ([(k v) blocks]) (hash-update! blocks-all k (lambda (st) (set-union st v)) (set)))
    (define turns (for/hash ([f fs] #:when (base-truth f)) (values (base-atom f) (base-turn f))))
    (for* ([d choices] [c0 (chains-of d true-facts)] [c (in-value (weigh-in-chain c0 turns))] #:when c)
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
    (sort (for/list ([(ch subs) found])
            ;; v0.4: a chain also assumes every hypothesis stating a fact it uses, when no firm fact states it (the
            ;; same fact written twice, both times as a hypothesis, holds under either reading, so the subsets alone
            ;; cannot show it)
            (define used (for/list ([f (hash-ref ch 'facts)]) (hash-ref f 'fact)))
            (define firm-atoms (for/list ([f facts] #:unless (base-hypothesis f)) (atom->string (base-atom f))))
            (define from-subs (assumptions subs))
            (define from-use
              (for/list ([h hyps] #:when (and (member (atom->string (base-atom h)) used) (not (member (atom->string (base-atom h)) firm-atoms))
                                              (not (for/or ([a from-subs]) (and (equal? (hash-ref a 'fact) (atom->string (base-atom h))) (equal? (hash-ref a 'other_reading) (base-hypothesis h)))))))
                (hasheq 'fact (atom->string (base-atom h)) 'assumed "true" 'other_reading (base-hypothesis h)
                        'alternative (if (base-alternative h) (atom->string (base-alternative h)) 'null))))
            (hash-set ch 'assumes (append from-subs from-use)))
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
                                       (> (hash-ref a 'person_facts) (hash-ref b 'person_facts)))))))
    ;; v0.4: a chain leaves the choice open between its option and another when the same things said (the same
    ;; predicates from the same words: a copy of one sentence per option counts once) reach the other option too. A
    ;; chain that reaches only its own option picks it.
    (define (atom-of str) (with-handlers ([exn:fail? (lambda (e) #f)]) (read (open-input-string str))))
    (define (said-set c) (sort (remove-duplicates (for/list ([f (hash-ref c 'facts)] #:when (equal? (hash-ref f 'kind) "person"))
                                                    (format "~a@~a" (car (atom-of (hash-ref f 'fact))) (hash-ref f 'evidence))))
                               string<?))
    (set! chains (for/list ([c chains])
                   (hash-set c 'open_with
                             (sort (remove-duplicates
                                    (for/list ([c2 chains] #:when (and (not (equal? (hash-ref c2 'option) (hash-ref c 'option)))
                                                                       (equal? (said-set c2) (said-set c))))
                                      (hash-ref c2 'option)))
                                   string<?)))))
  ;; approvals constrain what a chain may rest on: a chain using an atom that conflicts with an approval fails
  (define (atom-of str) (with-handlers ([exn:fail? (lambda (e) #f)]) (read (open-input-string str))))
  (define (used-atoms c)
    (filter pair? (map atom-of (append (for/list ([f (hash-ref c 'facts)]) (hash-ref f 'fact))
                                       (for*/list ([st (hash-ref c 'steps)] [u (hash-ref st 'uses)] #:unless (regexp-match? #rx"^(no |later: |test: )" u)) u)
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
  (define first-turn
    (and binding (for/fold ([m #f]) ([t targets] #:when (and (number? (hash-ref t 'turn)) (for/or ([o (hash-ref t 'options)]) (member o (hash-ref binding 'options)))))
                   (if m (min m (hash-ref t 'turn)) (hash-ref t 'turn)))))
  ;; Norman, 2026-10-02: "count the reasons that answer the refusal". A reason the person states for the binding choice
  ;; (reason (for E) ...), even in a later turn, answers that choice: it counts from the choice, not after it.
  (define answers-the-choice
    (if binding
        (for/list ([r (hash-ref said-statements 'reasons)] #:when (and (equal? (hash-ref r 'by) "person")
                                            (for/or ([t targets]) (and (equal? (hash-ref t 'evidence) (hash-ref r 'for))
                                                                       (for/or ([o (hash-ref t 'options)]) (member o (hash-ref binding 'options)))))))
          (hash-ref r 'atom))
        '()))
  (define (after-the-choice? f) (and first-turn (number? (hash-ref f 'turn)) (> (hash-ref f 'turn) first-turn)
                                     (not (member (hash-ref f 'fact) answers-the-choice))))
  (define (agrees? c) (and (null? (hash-ref c 'conflicts)) (or (not binding) (member (hash-ref c 'option) (hash-ref binding 'options)))))
  (set! chains (for/list ([c chains])
                 (hash-set* c 'said_after_the_choice
                            ;; v0.4: events the chain uses that happened after the person first stated the choice that
                            ;; binds (the earliest statement naming any of its options). An event after the choice cannot
                            ;; have led to it. A state, belief, preference or habit voiced after it may have been held
                            ;; before: those are listed in voiced_after_the_choice, and still count.
                            (if (and binding first-turn) (for/list ([f (hash-ref c 'facts)] #:when (and (after-the-choice? f) (equal? (hash-ref f 'category) "event"))) (hash-ref f 'fact)) '())
                            'voiced_after_the_choice
                            (if (and binding first-turn) (for/list ([f (hash-ref c 'facts)] #:when (and (after-the-choice? f) (not (equal? (hash-ref f 'category) "event")) (equal? (hash-ref f 'kind) "person"))) (hash-ref f 'fact)) '())
                            ;; facts the chain uses that cite the very words of a choice (a stated reason is an item the
                            ;; chain may use, so it is not counted here)
                            'from_a_statement
                            (for/list ([f (hash-ref c 'facts)] #:when (and (not (equal? (hash-ref f 'evidence) ""))
                                                                           (not (member (atom-of (hash-ref f 'fact)) (hash-ref said-statements 'reason-atoms)))
                                                                           (for/or ([t targets]) (equal? (hash-ref t 'evidence) (hash-ref f 'evidence)))))
                              (hash-ref f 'fact))
                            'status (cond [(pair? (hash-ref c 'conflicts)) "conflicts with an approval"]
                                           [(agrees? c) "consistent"]
                                           [else "contradicts the statement"]))))
;; the strongest chains (Norman, 2026-09-30: "The human decisions and expressions are not accurate, usually contain
  ;; redundant, even contradicting information. that's part of the reasoning/searching -- find the strongest chains").
  ;; Among chains that agree with the statements, compared in order, with no weights:
  ;;   1. through_reason: it passes through a reason the person stated for the binding choice;
  ;;   2. clean: it rests on no event after the choice and not on the choice's own words;
  ;;   3. open_readings: it rests on fewer readings the words leave open;
  ;;   4. corroboration: more distinct evidence items state the facts it rests on (repetition corroborates).
  ;; A chain resting on a fact that contradicts a judgment has already failed (status).
  (define binding-evidence (if binding (for/list ([t targets] #:when (for/or ([o (hash-ref t 'options)]) (member o (hash-ref binding 'options)))) (hash-ref t 'evidence)) '()))
  (define binding-reasons (for/list ([p (hash-ref said-statements 'reasons-for)] #:when (member (car p) binding-evidence)) (atom->string (cdr p))))
  (define evidence-of (for/fold ([h (hash)]) ([f facts] #:when (base-evidence f))
                        (hash-update h (atom->string (base-atom f)) (lambda (st) (set-add st (format "~a" (base-evidence f)))) (set))))
  (define (strength c)
    (define people (remove-duplicates (for/list ([f (hash-ref c 'facts)] #:when (equal? (hash-ref f 'kind) "person")) (hash-ref f 'fact))))
    (hasheq 'through_reason (filter (lambda (a) (member a binding-reasons)) people)
            'clean (and (null? (hash-ref c 'said_after_the_choice)) (null? (hash-ref c 'from_a_statement)))
            'open_readings (length (hash-ref c 'assumes))
            'corroboration (set-count (for/fold ([st (set)]) ([a people]) (set-union st (hash-ref evidence-of a (set)))))))
  (define (key c) (let ([s (hash-ref c 'strength)])
                    (list (if (pair? (hash-ref s 'through_reason)) 1 0) (if (hash-ref s 'clean) 1 0) (- (hash-ref s 'open_readings)) (hash-ref s 'corroboration))))
  (define (key>? a b) (let loop ([a a] [b b]) (cond [(null? a) #f] [(> (car a) (car b)) #t] [(< (car a) (car b)) #f] [else (loop (cdr a) (cdr b))])))
  (set! chains (for/list ([c chains]) (if (equal? (hash-ref c 'status) "consistent") (hash-set c 'strength (strength c)) (hash-set c 'strength 'null))))
  (define best-key (for/fold ([m #f]) ([c chains] #:when (equal? (hash-ref c 'status) "consistent")) (if (or (not m) (key>? (key c) m)) (key c) m)))
  (set! chains (for/list ([c chains]) (hash-set c 'strongest (and best-key (equal? (hash-ref c 'status) "consistent") (equal? (key c) best-key)))))
  (define policy (or (clause-value form 'answer-with) 'strongest-chain))
  (unless (memq policy '(strongest-chain most-specific-chain all-chains)) (fail "answer-with must be strongest-chain, most-specific-chain or all-chains"))
  ;; the prediction uses chains that assume no hypothesis either way, when there are any
  (define live (filter agrees? chains))
  (define firm (filter (lambda (c) (null? (hash-ref c 'assumes))) live))
  (define pool (if (null? firm) live firm))
  ;; v0.4: a chain's specificity counts only facts said before the choice, and not taken from a statement of it
  (define (before-facts c)
    (length (remove-duplicates (for/list ([f (hash-ref c 'facts)]
                                          #:when (and (equal? (hash-ref f 'kind) "person")
                                                      (not (member (hash-ref f 'fact) (hash-ref c 'said_after_the_choice)))
                                                      (not (member (hash-ref f 'fact) (hash-ref c 'from_a_statement)))))
                                 (hash-ref f 'fact)))))
  (define best (for/fold ([m -1]) ([c pool]) (max m (before-facts c))))
  (define top (remove-duplicates (for/list ([c pool] #:when (= best (before-facts c))) (hash-ref c 'option))))
  (define basis (if (null? firm) "chains that depend on a hypothesis" "chains that assume no hypothesis"))
  (define answer
    (cond [(eq? policy 'all-chains) (hasheq 'answer 'null 'note "all-chains: no single answer is chosen")]
          [(null? chains) (hasheq 'answer 'null 'note "no chain reaches any option")]
          [(null? live) (hasheq 'answer 'null 'note (if binding (format "no chain agrees with the person's statement: ~a" (hash-ref binding 'words))
                                                        "every chain conflicts with a judgment"))]
          [(eq? policy 'strongest-chain)
           (let ([opts (remove-duplicates (for/list ([c chains] #:when (hash-ref c 'strongest)) (hash-ref c 'option)))])
             (if (= 1 (length opts))
                 (hasheq 'answer (car opts) 'note "the option of the strongest chains")
                 (hasheq 'answer 'null 'note (format "the strongest chains reach ~a" (string-join opts ", ")))))]
          [(= 1 (length top)) (hasheq 'answer (car top) 'note (format "among ~a, the one using the most facts about the person said before the choice (~a)" basis best))]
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
          ;; every statement as said; the reasons the person gave for the binding choice
          'statements (hash-set (hash-remove (hash-remove said-statements 'reason-atoms) 'reasons-for) 'judgments (for/list ([ap approvals]) (hash-set ap 'atom (atom->string (hash-ref ap 'atom)))))
          'stated_reasons (if binding
                              (for/list ([r (hash-ref said-statements 'reasons)]
                                         #:when (for/or ([c targets]) (and (equal? (hash-ref c 'evidence) (hash-ref r 'for))
                                                                           (for/or ([o (hash-ref c 'options)]) (member o (hash-ref binding 'options))))))
                                r)
                              '())
          'reasons (for/list ([(a bs) because-of])
                     (define f (for/first ([f facts] #:when (equal? (base-atom f) a)) f))
                     (hasheq 'fact (atom->string a) 'because (map atom->string bs) 'words (or (base-words f) "") 'turn (base-turn f)))
          'binding_statement (if binding (hash-remove (hash-remove binding 'order) 'options) 'null)
          'consistent_chains (length live)
          'targets (for/list ([t targets])
                     (hash-remove (hash-remove (hash-set t 'reproduced_by (count (lambda (c) (member (hash-ref c 'option) (hash-ref t 'options))) chains)) 'order) 'options))))
