#lang racket
(require json (file "../concepts-v0.2/accounts.rkt") (file "../concepts-v0.2/spaces.rkt")
         "data.rkt" "decisions.rkt")
(provide run-model read-model json-value)

(define (domain-account id dimensions rules basis)
  (for ([r rules])
    (match-define (list target condition expected) r)
    (need (and (hash-has-key? dimensions target) (hash-has-key? dimensions condition)) "Applicability rule names an absent dimension.")
    (make-value (hash-ref dimensions condition) expected))
  (interpretation id 'domain basis (hash 'dimensions dimensions 'applicability rules)
   (hash
    'view (op "A valid joint state and one of its applicable dimensions"
              '(retained-coordinate-identity explicit-loss) 'abstraction '(selected-quality-only)
              (lambda (a dimension)
                (role a 'state)
                (define v (hash-ref (operand-value a) dimension (lambda () (fail 'invalid "Dimension not in this domain."))))
                (when (eq? (operand-value v) 'na) (fail 'inapplicable "No view: this dimension does not apply to the joint state."))
                (struct-copy operand v
                  [provenance (append (operand-provenance a)
                                (list (hash 'view-of (interpretation-id (operand-meaning a))
                                            'retained dimension 'lost (remove dimension (sort (hash-keys dimensions) symbol<?))
                                            'scope "Analytical coordinate view; not an independent domain or full domain state.")))])))
    'valid (op "A constructed joint state" '(joint-applicability) 'judgment '(state)
               (lambda (a) (role a 'state) #t)))))

(define (make-state domain entries source)
  (need (eq? (interpretation-kind domain) 'domain) "State requires a domain.")
  (define dims (hash-ref (interpretation-parameters domain) 'dimensions))
  (define fields (pairs->hash entries))
  (need (equal? (sort (hash-keys dims) symbol<?) (sort (hash-keys fields) symbol<?)) "Give each domain dimension exactly once, using ? or na explicitly.")
  (define state-values
    (for/hash ([(id dim) dims])
      (define spec (hash-ref fields id))
      (need (<= 1 (length spec) 2) "State field expects value and optional unit.")
      (values id (make-value dim (first spec) (if (= (length spec) 2) (second spec) #f) #f (list source)))))
  (define rules (hash-ref (interpretation-parameters domain) 'applicability))
  (for ([r rules])
    (match-define (list target condition expected) r)
    (define condition-value (hash-ref state-values condition))
    (known condition-value)
    (define applies? (equal? (operand-value condition-value) expected))
    (define target-value (operand-value (hash-ref state-values target)))
    (need (if applies? (not (eq? target-value 'na)) (eq? target-value 'na))
          (format "Joint applicability violated: ~a applies exactly when ~a is ~a." target condition expected)))
  (for ([(id v) state-values])
    (when (eq? (operand-value v) 'na)
      (need (findf (lambda (r) (eq? (first r) id)) rules) "Inapplicable needs a domain applicability rule.")))
  (operand domain 'state state-values #f (list source)))

(define (bounds a)
  (known a)
  (match (operand-value a)
    [(list 'interval lo hi) (list (base (copy-value a lo)) (base (copy-value a hi)))]
    [_ (list (base a) (base a))]))
(define (property-account relation boundary)
  (define params (interpretation-parameters (operand-meaning relation)))
  (define left (hash-ref params 'left))
  (define right (hash-ref params 'right))
  (need (and (operand? boundary) (eq? (operand-meaning boundary) right)) "Boundary must use the declared reference quality.")
  (role boundary 'quantity)
  (define threshold (base boundary))
  (define (compatible a)
    (need (and (operand? a) (eq? (operand-meaning a) left)) "Property applies to its declared subject quality only.")
    (role a 'quantity))
  (define m
    (interpretation (string->symbol (format "~a@~a~a" (interpretation-id (operand-meaning relation))
                                            (operand-value boundary) (operand-unit boundary)))
     'property "One-domain slice of an explicitly aligned relation"
     (hash 'domain (hash-ref params 'left-domain) 'quality (interpretation-id left)
           'relation (interpretation-id (operand-meaning relation)) 'reference boundary 'threshold-base threshold)
     (hash
      'assess (op "A property and compatible possible values; compare all possibilities with its contextual boundary"
                  '(unit-invariance universal-inclusion universal-exclusion) 'judgment '(observations context)
                  (lambda (p a) (compatible a)
                    (cond [(eq? (operand-value a) 'empty) 'inconsistent]
                          [(eq? (operand-value a) '?) (if (<= threshold 0) 'included 'unresolved)]
                          [else (define b (bounds a))
                                (cond [(>= (first b) threshold) 'included]
                                      [(< (second b) threshold) 'excluded] [else 'unresolved])]))
                  (hash-ref params 'warrant))
      'refine (op "Accept this property as evidence with a source, restricting a compatible finite interval"
                  '(subset idempotence) 'knowledge-refinement '(referent prior-evidence world-state)
                  (lambda (p a source) (compatible a)
                    (need (string? source) "Refinement needs an evidence attribution.")
                    (define clipped
                      (if (eq? (operand-value a) 'empty) 'empty
                          (let ([b (bounds a)])
                            (if (< (second b) threshold) 'empty
                                (list 'interval (operand-value (from-base a (max threshold (first b))))
                                      (operand-value (from-base a (second b))))))))
                    (struct-copy operand a [value clipped]
                      [provenance (append (operand-provenance a)
                                          (list (hash 'accepted-property (interpretation-id m) 'source source
                                                      'effect 'knowledge-refinement)))]))
                  (hash-ref params 'warrant)))))
  (operand m 'property (interpretation-parameters m) #f
           (append (operand-provenance relation) (operand-provenance boundary))))

(define (relation-account id left-domain left right-domain right warrant)
  (for ([pair (list (list left-domain left) (list right-domain right))])
    (need (and (eq? (interpretation-kind (first pair)) 'domain)
               (eq? (interpretation-kind (second pair)) 'ratio)
               (eq? (hash-ref (hash-ref (interpretation-parameters (first pair)) 'dimensions)
                              (interpretation-id (second pair)) #f) (second pair)))
          "Alignment requires a ratio quality belonging to each named domain."))
  (define m
    (interpretation id 'relation "Subject duration is at least the reference duration under this explicit alignment"
     (hash 'left left 'right right 'left-domain (interpretation-id left-domain)
           'right-domain (interpretation-id right-domain) 'warrant warrant)
     (hash 'specialize
       (op "The declared reference quantity; base units denote aligned durations"
           '(fiber-equivalence unit-invariance) 'model-specialization '(subject-observations)
           (lambda (r boundary) (property-account r boundary)) warrant))))
  (operand m 'relation (hash 'left-domain (interpretation-id left-domain) 'right-domain (interpretation-id right-domain)) #f (list warrant)))

(define (concept-account id dims rules basis)
  (for ([rule rules])
    (match-define (list name input trigger output expected warrant) rule)
    (need (and (hash-has-key? dims input) (hash-has-key? dims output)) "Expectation names an absent quality.")
    (make-value (hash-ref dims input) trigger)
    (make-value (hash-ref dims output) expected))
  (need (= (length rules) (length (remove-duplicates (map first rules)))) "Duplicate expectation name.")
  (interpretation id 'concept basis (hash 'dimensions dims 'rules rules)
   (hash
    'expect (op "An attributed category instance and a declared qualitative association"
                '(observation-precedence no-observation-write no-membership-inference)
                'defeasible-inference '(observations attributed-category)
                (lambda (a name)
                  (role a 'instance)
                  (define rule (findf (lambda (r) (eq? (first r) name)) rules))
                  (unless rule (fail 'unsupported "Association is not declared by this concept."))
                  (match-define (list _ input trigger output expected warrant) rule)
                  (define observed (operand-value a))
                  (define x (hash-ref observed input)) (known x)
                  (define y (hash-ref observed output))
                  (define active (equal? (operand-value x) trigger))
                  (hash 'status (cond [(not active) 'inactive]
                                      [(eq? (operand-value y) '?) 'expected]
                                      [(equal? (operand-value y) expected) 'confirmed]
                                      [else 'defeated])
                        'expected (if active expected #f) 'observed (operand-value y)
                        'attributed-category id 'membership 'not-inferred
                        'dependencies (list (hash 'quality input 'observed (operand-value x))
                                            (hash 'association name 'warrant warrant))
                        'kind 'qualitative-expectation 'probability 'unavailable 'causal-claim #f)))
    'observe (op "New compatible observation with attribution; this operation does not retract a conflicting observation"
                 '(observation-retention immutable-predecessor) 'knowledge-refinement '(attributed-category world-state)
                 (lambda (a field new source)
                   (role a 'instance)
                   (need (and (hash-has-key? dims field) (operand? new) (string? source)) "Observation needs a declared quality, interpreted value, and source.")
                   (define old (hash-ref (operand-value a) field))
                   (same old new) (known new)
                   (unless (or (eq? (operand-value old) '?) (equal? (operand-value old) (operand-value new)))
                     (fail 'inconsistent "Conflicting observations: explicit belief revision is outside this candidate."))
                   (struct-copy operand a [value (hash-set (operand-value a) field new)]
                     [provenance (append (operand-provenance a) (list (hash 'observation field 'source source)))]))))))

(define (process-account id quality prerequisites warrant pending)
  (need (eq? (interpretation-kind quality) 'ratio) "Conserved quantity needs a ratio account.")
  (need (and (pair? prerequisites) (andmap symbol? prerequisites)
             (= (length prerequisites) (length (remove-duplicates prerequisites)))) "Process prerequisites must be explicit and distinct.")
  (define m
    (interpretation id 'process "Idealized transfer conserving a declared quantity if all prerequisites hold"
     (hash 'quality quality 'prerequisites prerequisites 'warrant warrant)
     (for/fold ([operations (hash
      'predict (op "A quantity and explicit yes/no/? evidence for every process prerequisite"
                   '(conditional-conservation prediction-is-not-occurrence) 'world-process-prediction '(declared-quantity-under-model)
                   (lambda (p a evidence)
                     (need (and (operand? a) (eq? (operand-meaning a) quality)) "Wrong conserved quality.")
                     (role a 'quantity) (number-value a)
                     (need (hash? evidence) "Process conditions must be explicit.")
                     (need (andmap (lambda (k) (member k prerequisites)) (hash-keys evidence)) "Undeclared process condition.")
                     (need (andmap (lambda (v) (member v '(yes no ?))) (hash-values evidence)) "Conditions take yes, no, or ?.")
                     (when (member 'no (hash-values evidence)) (fail 'inapplicable "A required conservation condition is false."))
                     (unless (andmap (lambda (k) (eq? (hash-ref evidence k '?) 'yes)) prerequisites)
                       (fail 'unknown "Required process evidence is missing or unknown."))
                     (hash 'kind 'conditional-prediction 'before a 'after a 'conditions evidence
                           'warrant warrant 'occurred #f 'new-observation #f)) warrant))])
               ([entry pending])
       (need (not (hash-has-key? operations (car entry))) "Duplicate process operation contract.")
       (hash-set operations (car entry) (cdr entry)))))
  (operand m 'process (hash 'conserved-quality (interpretation-id quality) 'prerequisites prerequisites) #f (list warrant)))

(define (run-model form)
  (define env (make-hash))
  (define queries '())
  (define (put id value)
    (need (and (symbol? id) (not (hash-has-key? env id))) "Identifiers must be unique symbols.")
    (hash-set! env id value))
  (define (get id) (hash-ref env id (lambda () (fail 'invalid (format "Unknown reference: ~a" id)))))
  (define (resolved id)
    (define v (get id))
    (if (answer? v)
        (begin (need (eq? (answer-status v) 'ok) "A declaration cannot depend on a failed binding.") (answer-value v)) v))
  (define (meaning id)
    (define x (get id)) (need (interpretation? x) "Expected a dimension, domain, or concept interpretation.") x)
  (define (dimensions ids) (for/hash ([id ids])
    (define m (meaning id))
    (need (member (interpretation-kind m) '(nominal ordinal ordered measured affine angular ratio)) "Expected a dimension.")
    (values id m)))
  (define (evaluate expr)
    (match expr
      [(? symbol?) (get expr)]
      [(? finite-real?) expr]
      [(list (or 'label 'text) x) x]
      [(list 'truth (and x (or #t #f '?))) x]
      [(list 'labels (? symbol? xs) ...) xs]
      [(list 'region space expression) (make-region 'finite-region (meaning space) expression)]
      [(list 'description space (list 'about about ...) (list 'claims claims ...) (list 'values fields ...))
       (make-description (meaning space) about (map resolved claims) fields)]
      [(list 'prototype category (list 'source (? string? source)) (list 'values fields ...))
       (make-prototype (resolved category) source fields)]
      [(list 'value dim value units ...) (need (<= (length units) 1) "At most one unit.")
       (make-value (meaning dim) value (and (pair? units) (first units)))]
      [(list 'observation dim (list 'source (? string? source)) spec)
       (make-observation (meaning dim) source spec)]
      [(list 'category dim (? exact-integer? code)) (make-coded-value (meaning dim) code)]
      [(list 'record (list 'source (? string? source)) fields ...)
       (make-record 'record source
         (for/list ([field fields])
           (match field [(list name expr) (list name (unwrap (evaluate expr)))]
             [_ (fail 'invalid "A record entry needs a field name and interpreted expression.")])))]
      [(list 'difference dim value units ...) (need (<= (length units) 1) "At most one unit.")
       (make-value (meaning dim) value (and (pair? units) (first units)) 'difference)]
      [(list 'state domain (list 'source (? string? source)) fields ...)
       (make-state (meaning domain) fields source)]
      [(list 'instance concept (list 'source (? string? source)) fields ...)
       (define m (meaning concept)) (need (eq? (interpretation-kind m) 'concept) "Instance needs a concept.")
       (define dims (hash-ref (interpretation-parameters m) 'dimensions))
       (define specs (pairs->hash fields))
       (need (equal? (sort (hash-keys dims) symbol<?) (sort (hash-keys specs) symbol<?)) "Instance requires each declared quality, with ? for unknown.")
       (define instance-values (for/hash ([(id d) dims])
         (define spec (hash-ref specs id)) (need (= (length spec) 1) "This instance account accepts nominal observations.")
         (need (eq? (interpretation-kind d) 'nominal) "Instance account currently requires nominal qualities.")
         (define v (make-value d (first spec) #f #f (list source)))
         (need (not (member (operand-value v) '(na empty))) "Use unknown for absent instance observations.")
         (values id v)))
       (operand m 'instance instance-values #f (list (hash 'attributed-category concept 'source source)))]
      [(list 'conditions pairs ...) (define h (pairs->hash pairs))
       (for/hash ([(k v) h]) (need (= (length v) 1) "Condition takes exactly one value.") (values k (first v)))]
      [(list 'call name arguments ...) (call-operation name (map evaluate arguments))]
      [_ (fail 'invalid (format "Unknown expression: ~s" expr))]))
  (define (unwrap result)
    (if (answer? result)
        (begin (need (eq? (answer-status result) 'ok) "A declaration cannot depend on a failed operation.")
               (answer-value result)) result))
  (define (compile-content expression)
    (match expression
      [(list 'datum id) (list 'interpreted (resolved id))]
      [(list 'quality id) (list 'quality-account (meaning id))]
      [(list 'value _ _ _ ...) (list 'interpreted (unwrap (evaluate expression)))]
      [(list 'category _ _) (list 'interpreted (unwrap (evaluate expression)))]
      [(list 'difference (? symbol? _) _ _ ...) (list 'interpreted (unwrap (evaluate expression)))]
      ;; Internal objects cannot be forged by surface input, including unreachable content.
      [(list (or 'interpreted 'quality-account) _ ...) (fail 'invalid "Internal content constructors are not surface syntax.")]
      [(? list?) (map compile-content expression)]
      [_ expression]))
  (define (safely expr)
    (with-handlers ([exn:semantic? (lambda (e) (answer (exn:semantic-status e) #f '() (exn-message e)))])
      (define result (evaluate expr))
      (if (answer? result) result (answer 'ok result '() #f))))
  (match form
    [(list 'decision-model id (list 'version "decision-v0.2") declarations ...)
     (for ([decl declarations])
       (match decl
         [(list 'dimension id (? string? description)
                (list 'coded order (list 'scope scope) (list 'warrant (? string? warrant)) entries ...))
          (put id (coded-account id description order scope warrant entries))]
         [(list 'dimension id (? string? description) spec) (put id (dimension-account id description spec))]
         [(list 'decision id clauses ...)
          (put id (make-decision id clauses compile-content evaluate))]
         [(list 'space id (list 'domains ids ...) (list 'regions 'finite-boxes))
          (put id (make-space id (map meaning ids)))]
         [(list 'property id domain (list 'in space) expression)
          (put id (make-property id (meaning space) (meaning domain) expression))]
         [(list 'concept id (list 'in space) (list 'boundary boundary) (list 'parents parents ...)
                (list 'typical defaults ...) (list 'basis (? string? basis)))
          (define parsed (for/list ([d defaults])
            (match d [(list property (and value (or 'yes 'no))) (list (resolved property) value)]
              [_ (fail 'invalid "Typical declaration needs a property and yes/no.")])))
          (put id (make-category id (meaning space) (and (not (eq? boundary '?)) (resolved boundary))
                                  (map resolved parents) parsed basis))]
         [(list 'geometry id (list 'in space) (list 'within 'euclidean) (list 'across 'additive)
                (list 'domain-weights dw ...) (list 'dimension-weights qw ...) (list 'warrant (? string? warrant)))
          (put id (make-geometry id (meaning space) dw qw warrant))]
         [(list 'domain id (list 'dimensions ids ...) (list 'basis (? string? basis)) rules ...)
          (need (= (length ids) (length (remove-duplicates ids))) "Duplicate domain dimension.")
          (define parsed (for/list ([rule rules])
            (match rule [(list 'requires target (list condition expected)) (list target condition expected)]
              [_ (fail 'invalid "Unknown domain requirement.")])))
          (put id (domain-account id (dimensions ids) parsed basis))]
         [(list 'relation id (list 'at-least ld l rd r) (list 'warrant (? string? warrant)))
          (put id (relation-account id (meaning ld) (meaning l) (meaning rd) (meaning r) warrant))]
         [(list 'concept id (list 'dimensions ids ...) (list 'basis (? string? basis)) rules ...)
          (need (= (length ids) (length (remove-duplicates ids))) "Duplicate concept dimension.")
          (define parsed (for/list ([rule rules])
            (match rule [(list 'expectation name (list 'when input trigger) (list 'then output expected) (list 'warrant (? string? warrant)))
                         (list name input trigger output expected warrant)]
              [_ (fail 'invalid "Unknown concept relationship.")])))
          (put id (concept-account id (dimensions ids) parsed basis))]
         [(list 'process id (list 'conserves quality) (list 'requires prerequisites ...) (list 'warrant (? string? warrant)) pending ...)
          (define parsed (for/list ([declaration pending])
            (match declaration
              [(list 'unimplemented (? symbol? name) (list 'requires (? string? requires))
                     (list 'laws (? symbol? laws) ...) (list 'effect (? symbol? effect))
                     (list 'preserves (? symbol? preserves) ...) (list 'warrant (? string? basis)))
               (cons name (op requires laws effect preserves #f basis))]
              [_ (fail 'invalid "An unimplemented operation needs its explicit semantic contract.")])))
          (put id (process-account id (meaning quality) prerequisites warrant parsed))]
         [(list 'bind id expr) (put id (safely expr))]
         [(list 'query id expr) (need (not (assoc id queries)) "Duplicate query identifier.")
          (set! queries (append queries (list (cons id (safely expr)))))]
         [_ (fail 'invalid (format "Unknown declaration: ~s" decl))]))
     (hash 'status 'ok 'version "decision-v0.2" 'model id
           'queries (for/list ([q queries]) (hash 'id (car q) 'result (cdr q))))]
    [_ (fail 'invalid "Expected one decision-model with version decision-v0.2.")]))

(define (read-model [in (current-input-port)])
  (parameterize ([read-accept-reader #f] [read-accept-lang #f] [read-accept-graph #f])
    (define form (read in))
    (unless (eof-object? (read in)) (fail 'invalid "Exactly one model is allowed.")) form))
(define (json-value x)
  (cond
    [(answer? x) (hash 'status (json-value (answer-status x)) 'value (json-value (answer-value x))
                       'trace (json-value (answer-trace x)) 'reason (json-value (answer-reason x)))]
    [(operand? x) (hash 'interpretation (json-value (interpretation-id (operand-meaning x)))
                        'role (json-value (operand-role x)) 'value (json-value (operand-value x))
                        'unit (json-value (operand-unit x)) 'provenance (json-value (operand-provenance x)))]
    [(interpretation? x) (hash 'id (json-value (interpretation-id x)) 'account (json-value (interpretation-kind x))
                              'meaning (interpretation-description x) 'parameters (json-value (interpretation-parameters x))
                              'operations (for/hash ([(k c) (interpretation-operations x)]) (values k (json-value (contract-info c)))))]
    [(hash? x) (for/hash ([(k v) x]) (values k (json-value v)))]
    [(list? x) (map json-value x)]
    [(eq? x 'null) 'null]
    [(symbol? x) (symbol->string x)]
    [(and (rational? x) (exact? x) (not (integer? x))) (exact->inexact x)]
    [else x]))
