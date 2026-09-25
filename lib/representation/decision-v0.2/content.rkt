#lang racket
(require "signatures.rkt" (file "../concepts-v0.2/accounts.rkt"))
(provide grammar-version parse-decision read-decision term-of contexts-of occurrences-of
         evaluate-expression probability-of response-for interval-intersection
         (all-from-out "signatures.rkt"))
(define grammar-version "decision-v0.2")
(struct model (source definitions kinds contexts) #:transparent)
(define (bad fmt . args) (fail 'invalid (apply format fmt args)))
(define (id? x) (and (symbol? x) (regexp-match? #px"^[A-Za-z][A-Za-z0-9-]*$" (symbol->string x))))
(define (phrase? x)
  (and (string? x) (positive? (string-length (string-trim x)))
       (<= (string-length x) 100) (<= (length (string-split x)) 8)
       (not (regexp-match? #px"[.!?;\n\r]" x))))
(define (finite-number? x) (and (real? x) (rational? x)))
(define entity-kinds '(person group object place institution model))
(define (quantity-kind? t) (and (pair? t) (eq? (car t) 'quantity)))
(define (same-state? a b)
  (match* (a b)
    [(`(interpreted ,x) `(interpreted ,y))
     (and (eq? (operand-meaning x) (operand-meaning y))
          (eq? (operand-role x) (operand-role y))
          (if (memq (interpretation-kind (operand-meaning x)) '(affine ratio))
              (= (base x) (base y)) (equal? (operand-value x) (operand-value y))))]
    [(_ _) (equal? a b)]))
(define (compatible? actual expected)
  (or (eq? actual 'unknown) (equal? actual expected)
      (and (eq? expected 'quantity) (quantity-kind? actual))
      (and (eq? expected 'content) (memq actual '(truth permission)))
      (match expected [`(kind ,ks ...) (ormap (lambda (k) (compatible? actual k)) ks)] [_ #f])))

(define (parse-decision input)
  (define source (if (model? input) (model-source input) input))
  (define-values (decision-id clauses)
    (match source [`(decision ,(? id? id) ,cs ...) (values id cs)]
      [_ (bad "expected (decision ID Clause ...)")]))
  (define defs (make-hasheq))
  (define kinds (make-hasheq))
  (define contexts '())
  (define alternatives-count 0)
  (define subject-count 0)
  (define (put! id definition [kind #f])
    (unless (id? id) (bad "invalid identifier ~s" id))
    (when (hash-has-key? defs id) (bad "duplicate identifier ~s" id))
    (hash-set! defs id definition)
    (when kind (hash-set! kinds id kind)))
  (put! decision-id `(decision-ref ,decision-id) 'decision)
  (for ([c clauses])
    (match c
      [`(subject ,label)
       (unless (phrase? label) (bad "subject needs a short noun phrase"))
       (set! subject-count (add1 subject-count))]
      [`(entity ,id ,kind ,label)
       (unless (and (memq kind entity-kinds) (phrase? label)) (bad "invalid entity kind/phrase ~s" c))
       (put! id c kind)]
      [`(dimension ,_ ,_ ,_) (bad "Declare an operation-bearing dimension at model scope; use (quality ID) here.")]
      [`(define ,id ,expression) (put! id expression)]
      [`(alternatives ,completeness ,options ...)
       (set! alternatives-count (add1 alternatives-count))
       (unless (memq completeness '(open closed)) (bad "alternatives must be open or closed"))
       (when (and (eq? completeness 'closed) (< (length options) 2))
         (bad "closed choice space needs at least two grounded options"))
       (for ([o options])
         (match o [`(option ,id ,expression) (put! id o 'option)]
           [_ (bad "option must be (option ID Expression), not an action hidden in an ID")]))]
      [`(context ,expression) (set! contexts (append contexts (list expression)))]
      [_ (bad "unknown or malformed clause ~s" c)]))
  (unless (= subject-count 1) (bad "exactly one subject phrase required"))
  (unless (= alternatives-count 1) (bad "exactly one alternatives clause required; open may be empty"))
  (define active '())
  (define (reference-kind id)
    (unless (hash-has-key? defs id) (bad "unbound reference ~s" id))
    (when (memq id active) (bad "cyclic content definition ~s" id))
    (hash-ref kinds id
      (lambda ()
        (define old active) (set! active (cons id active))
        (define result (infer (hash-ref defs id)))
        (set! active old) (hash-set! kinds id result) result)))
  (define (head-value e)
    (match e [`(ref ,id) (reference-kind id) (head-value (hash-ref defs id))] [_ e]))
  (define (known-state e)
    (define value (head-value e))
    (unless (or (boolean? value)
                (match value
                  [`(interpreted ,v) (and (operand? v) (not (member (operand-value v) '(? na empty)))
                                          (not (list? (operand-value v))))]
                  [`(entity ,_ object ,_) #t]
                  [_ #f]))
      (bad "support/mass states require known literal quantities, objects or truths; use open support for missing states"))
    value)
  (define (check! value spec)
    (match spec
      ['phrase (unless (phrase? value) (bad "expected short phrase, got ~s" value))]
      ['unit (unless (id? value) (bad "expected nominal unit, got ~s" value))]
      ['number (unless (finite-number? value) (bad "expected finite number, got ~s" value))]
      ['number? (unless (or (eq? value '?) (finite-number? value)) (bad "expected finite number or ?"))]
      ['probability (unless (and (finite-number? value) (exact? value) (<= 0 value 1))
                      (bad "mass requires exact probability in [0,1]"))]
      ['truth (unless (or (boolean? value) (eq? value '?)) (bad "expected #t, #f or ?"))]
      [`(enum ,values ...) (unless (memq value values) (bad "expected enum ~s, got ~s" values value))]
      ['(relations)
       (unless (and (list? value) (pair? value) (andmap (lambda (r) (memq r interval-relations)) value)
                    (= (length value) (length (remove-duplicates value))))
         (bad "expected a nonempty set of declared interval relations"))]
      [_ (define t (infer value))
         (unless (compatible? t spec) (bad "expected ~s, got ~s in ~s" spec t value))]))
  (define (check-arguments! values specs)
    (cond
      [(null? specs) (unless (null? values) (bad "too many operands"))]
      [else
       (match (car specs)
         [`(many ,spec ,minimum)
          (unless (and (null? (cdr specs)) (>= (length values) minimum)) (bad "wrong variadic arity"))
          (for ([v values]) (check! v spec))]
         [_ (when (null? values) (bad "missing operand"))
            (check! (car values) (car specs))
            (check-arguments! (cdr values) (cdr specs))])]))
  (define (same-quality! args)
    (define ts (map infer args))
    (define units (remove-duplicates (filter quantity-kind? ts)))
    (when (> (length units) 1) (bad "incompatible quality identities or value roles"))
    (if (null? units) 'unknown (car units)))
  (define (infer e)
    (match e
      ['? 'unknown]
      [(? boolean?) 'truth]
      [`(ref ,(? id? id)) (reference-kind id)]
      [`(interpreted ,(? operand? v))
       (unless (memq (interpretation-kind (operand-meaning v)) '(nominal ordinal ordered measured affine angular ratio coded))
         (bad "Content datum needs a dimension value, not an arbitrary record or process"))
       (list 'quantity (operand-meaning v) (operand-role v))]
      [`(quality-account ,(? interpretation? d))
       (unless (memq (interpretation-kind d) '(nominal ordinal ordered measured affine angular ratio coded))
         (bad "Expected a quality interpretation")) 'dimension]
      [`(,op ,args ...)
       (define sig (hash-ref signatures op (lambda () (bad "undefined semantic operator ~s" op))))
       (check-arguments! args (signature-operands sig))
       (case op
         [(difference < <= = > >=)
          (define t (same-quality! args))
          (unless (eq? t 'unknown)
            (define methods (interpretation-operations (second t)))
            (define operation (if (eq? op 'difference) 'difference
                                  (if (and (eq? op '=) (hash-has-key? methods 'equal)) 'equal 'compare)))
            (unless (hash-has-key? methods operation) (bad "Quality does not license ~a" operation))
            (when (and (eq? op 'difference) (not (memq (third t) '(point quantity))))
              (bad "Difference requires two positions or quantities")))
          (if (eq? op 'difference)
              (if (eq? t 'unknown) t (list 'quantity (second t) 'difference)) 'content)]
         [(measurement reference)
          (define d (head-value (if (eq? op 'measurement) (second args) (second args))))
          (define q (infer (third args)))
          (when (and (not (eq? d '?)) (quantity-kind? q)
                     (not (eq? (second d) (second q))))
            (bad "Value interpretation differs from declared quality"))
          'content]
         [(range)
          (unless (<= (second args) (third args)) (bad "reversed support bounds"))
          (define d (head-value (first args)))
          (unless (and (list? d) (eq? (car d) 'quality-account)
                       (memq (interpretation-kind (second d)) '(ratio affine)))
            (bad "Range needs an affine or ratio quality"))
          (when (and (eq? (interpretation-kind (second d)) 'ratio) (< (second args) 0))
            (bad "Ratio support must be nonnegative"))
          'support]
         [(uncertain)
          (define d (head-value (third args)))
          (define s (head-value (fourth args)))
          (define support-unit
            (match s
              [`(range ,d ,_ ,_) (second (head-value d))]
              [`(possibilities ,_ ,first-value ,rest ...)
               (define t (infer first-value))
               (and (quantity-kind? t) (second t))]
              [_ #f]))
          (when (and support-unit (not (eq? d '?)) (not (eq? support-unit (second d))))
            (bad "uncertainty support quality differs from dimension"))
          'content]
         [(possibilities)
          (define values (cdr args))
          (when (and (eq? (car args) 'closed) (null? values)) (bad "closed support cannot be empty"))
          (when (member '? values) (bad "unknown is not a support value; use open support"))
          (define ts (remove-duplicates (map infer values)))
          (when (> (length ts) 1) (bad "heterogeneous support kinds or units"))
          (when (< (length (remove-duplicates (map known-state values) same-state?)) (length values))
            (bad "duplicate support value"))
          'support]
         [(mass) (known-state (first args)) 'mass]
         [(distribution)
          (define support (head-value (car args)))
          (match support
            [`(possibilities closed ,values ...)
             (define masses (map head-value (cdr args)))
             (define states (map (lambda (m) (known-state (second m))) masses))
             (unless (and (= (length states) (length (remove-duplicates states same-state?)))
                          (= (length states) (length values))
                          (andmap (lambda (v) (member (known-state v) states same-state?)) values))
               (bad "distribution must assign every closed support value exactly once"))
             (unless (= (apply + (map third masses)) 1) (bad "probabilities must sum exactly to one"))]
            [_ (bad "distribution requires known finite closed support, not a range or open support")])
          'distribution]
         [(compare prefer)
          (define left (head-value (second args)))
          (define right (head-value (third args)))
          (when (and (not (eq? left '?)) (not (eq? right '?)) (equal? left right))
            (bad "comparison requires distinct known endpoints"))
          (signature-result sig)]
         [(requests commands permission)
          (define a (head-value (third args)))
          (when (and (pair? a) (memq (car a) '(visit travel smoke witness choose accept reject))
                     (not (eq? (head-value (second a)) '?))
                     (not (eq? (head-value (second args)) '?))
                     (not (equal? (head-value (second a)) (head-value (second args)))))
            (bad "recipient and action agent disagree"))
          (signature-result sig)]
         [else (signature-result sig)])]
      [_ (bad "bare data or prose cannot replace an expression: ~s" e)]))
  ;; All definitions are typechecked, including unreachable ones. Binding is not assertion.
  (for ([(id e) (in-hash defs)])
    (if (eq? (hash-ref kinds id #f) 'option)
        (match e [`(option ,_ ,body) (check! body '(kind content action plan))])
        (reference-kind id)))
  ;; Option references must not permit recursive option bodies.
  (define (acyclic! e path)
    (match e
      [`(ref ,id)
       (when (memq id path) (bad "cyclic content/option reference ~s" id))
       (define d (hash-ref defs id))
       (unless (and (pair? d) (memq (car d) '(entity dimension decision-ref)))
         (acyclic! d (cons id path)))]
      [(? list?) (for ([x e]) (acyclic! x path))]
      [_ (void)]))
  (for ([(id e) (in-hash defs)]) (acyclic! e (list id)))
  (for ([e contexts]) (check! e 'content))
  (model source (make-immutable-hasheq (hash->list defs))
         (make-immutable-hasheq (hash->list kinds)) contexts))

(define (read-decision in)
  (parameterize ([read-accept-reader #f] [read-accept-lang #f] [read-accept-graph #f])
    (define p (read in))
    (unless (eof-object? (read in)) (bad "exactly one program required"))
    (parse-decision p)))
(define (deref m e)
  (match e [`(ref ,id) (hash-ref (model-definitions m) id (lambda () (bad "unbound reference ~s" id)))]
    [_ e]))
(define (expand m e)
  (match e
    [`(ref ,id)
     (define d (deref m e))
     (if (and (pair? d) (memq (car d) '(entity dimension decision-ref))) d (expand m d))]
    [(? list?) (map (lambda (x) (expand m x)) e)]
    [_ e]))
(define (term-of p id) (define m (parse-decision p)) (expand m `(ref ,id)))
(define (contexts-of p)
  (define m (parse-decision p))
  (map (lambda (e) (expand m e)) (model-contexts m)))
;; Only outermost reported occurrences of an operator; never flatten beliefs/intentions.
(define (occurrences-of p op)
  (unless (hash-has-key? signatures op) (bad "unknown query operator ~s" op))
  (filter (lambda (e) (and (pair? e) (eq? (car e) op))) (contexts-of p)))

(define (evaluate-expression p expression)
  (define m (parse-decision p))
  (define fresh
    (let loop ([id 'QueryResult]) (if (hash-has-key? (model-definitions m) id)
                                  (loop (string->symbol (string-append (symbol->string id) "X"))) id)))
  (parse-decision (append (model-source m) (list `(define ,fresh ,expression))))
  (define trace '())
  (define (invoke op operands)
    (define result (call-operation op operands))
    (set! trace (append trace (answer-trace result)))
    (unless (eq? (answer-status result) 'ok) (fail (answer-status result) (answer-reason result)))
    (answer-value result))
  (define (calculate e)
    (define x (expand m e))
    (match x
      ['? '?]
      [(? boolean?) x]
      [`(interpreted ,v) v]
      [`(difference ,a ,b)
       (define av (calculate a)) (define bv (calculate b))
       (if (or (eq? av '?) (eq? bv '?)) '? (invoke 'difference (list av bv)))]
      [`(,(and op (or '< '<= '= '> '>=)) ,a ,b)
       (define av (calculate a)) (define bv (calculate b))
       (if (or (eq? av '?) (eq? bv '?)) '?
           (if (and (eq? op '=) (hash-has-key? (interpretation-operations (operand-meaning av)) 'equal))
               (invoke 'equal (list av bv))
               (and (memq (invoke 'compare (list av bv))
                          (hash-ref (hash '< '(less) '<= '(less equal) '= '(equal)
                                          '> '(greater) '>= '(greater equal)) op)) #t)))]
      [`(not ,a) (define v (truth-of a)) (if (boolean? v) (not v) '?)]
      [`(and ,xs ...)
       (define vs (map truth-of xs))
       (cond [(member #f vs) #f] [(andmap (lambda (v) (eq? v #t)) vs) #t] [else '?])]
      [`(or ,xs ...)
       (define vs (map truth-of xs))
       (cond [(member #t vs) #t] [(andmap (lambda (v) (eq? v #f)) vs) #f] [else '?])]
      [_ '?]))
  (define (truth-of e)
    (with-handlers ([exn:semantic? (lambda (x) (if (eq? (exn:semantic-status x) 'unknown) '? (raise x)))])
      (calculate e)))
  (with-handlers ([exn:semantic? (lambda (e) (answer (exn:semantic-status e) #f trace (exn-message e)))])
    (answer 'ok (calculate expression) trace #f)))

(define (probability-of p distribution-id value)
  (define m (parse-decision p))
  (unless (eq? (hash-ref (model-kinds m) distribution-id #f) 'distribution)
    (bad "probability query requires a distribution, never a valuation weight or support"))
  (define distribution (term-of m distribution-id))
  ;; Validate the query value in the program's namespace; never interpret an arbitrary
  ;; host value as a support state. This also rejects unresolved refs and hidden code.
  (define fresh
    (let loop ([id 'ProbabilityQuery])
      (if (hash-has-key? (model-definitions m) id)
          (loop (string->symbol (string-append (symbol->string id) "X"))) id)))
  (define probe (parse-decision (append (model-source m) (list `(define ,fresh ,value)))))
  (define actual-kind (hash-ref (model-kinds probe) fresh))
  (unless (or (quantity-kind? actual-kind) (memq actual-kind '(object truth unknown)))
    (bad "probability value needs a quantity, object or truth value"))
  (define target (if (quantity-kind? actual-kind) (let ([r (evaluate-expression m value)])
      (unless (eq? (answer-status r) 'ok) (fail (answer-status r) (answer-reason r)))
      `(interpreted ,(answer-value r))) (expand m value)))
  (define (value-kind v)
    (match v
      [`(interpreted ,v) (list 'quantity (operand-meaning v) (operand-role v))]
      [`(entity ,_ ,k ,_) k]
      [(? boolean?) 'truth]
      [_ 'unknown]))
  (define expected-kind (value-kind (second (third distribution))))
  (unless (or (eq? actual-kind 'unknown) (equal? actual-kind expected-kind))
    (bad "probability value kind/unit differs from distribution support"))
  (cond [(or (eq? target '?) (match target [`(interpreted ,v) (eq? (operand-value v) '?)] [_ #f])) '?]
        [else (define found (findf (lambda (entry) (same-state? (second entry) target)) (cddr distribution)))
              (if found (third found) 'not-in-support)]))

(define (response-for p implementation-id cue-truth)
  (unless (or (boolean? cue-truth) (eq? cue-truth '?)) (bad "cue status must be #t/#f/?"))
  (define implementation (term-of p implementation-id))
  (match implementation
    [`(implementation ,owner ,goal ,cue ,response)
     (unless (member implementation (contexts-of p))
       (bad "implementation is only described, not a top-level reported commitment"))
     (cond [(eq? cue-truth #t) (list 'prescribed response)]
           [(eq? cue-truth #f) '(inactive)]
           [else '(pending)])]
    [_ (bad "expected implementation commitment")]))
(define (interval-intersection . sets)
  (when (null? sets) (bad "at least one interval-relation set required"))
  (for ([s sets])
    (unless (and (list? s) (pair? s) (andmap (lambda (r) (memq r interval-relations)) s))
      (bad "invalid interval-relation set")))
  (define result (filter (lambda (r) (andmap (lambda (s) (member r s)) sets)) interval-relations))
  (if (null? result) 'conflict result))
