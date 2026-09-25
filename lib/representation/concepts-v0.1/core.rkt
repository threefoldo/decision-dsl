#lang racket
(require racket/match racket/list)
(provide grammar-version run-model read-model json-value)

(define grammar-version "concepts-v0.1")
(define (fail fmt . args) (apply error 'concepts-v0.1 fmt args))
(define (need condition fmt . args) (unless condition (apply fail fmt args)))
(define (finite? x) (and (real? x) (rational? x)))
(define (positive-finite? x) (and (finite? x) (> x 0)))
(define (unique? xs) (= (length xs) (length (remove-duplicates xs))))
(define (json-value x)
  (cond [(hash? x) (for/hash ([(k v) x]) (values k (json-value v)))]
        [(list? x) (map json-value x)]
        [(symbol? x) (symbol->string x)]
        [(and (number? x) (exact? x) (not (integer? x))) (exact->inexact x)]
        [else x]))
(define (read-model [in (current-input-port)])
  (parameterize ([read-accept-reader #f] [read-accept-lang #f] [read-accept-graph #f])
    (define datum (read in))
    (need (eof-object? (read in)) "expected one model datum")
    datum))

(define (run-model datum)
  (define bindings (make-hasheq))
  (define query-names '())
  (define queries '())
  (define dimension-ids '())
  (define domain-ids '())
  (define space-id #f)
  (define model-evidence #f)
  (define version-seen? #f)
  (define queries-started? #f)
  (define (get id kinds)
    (need (and (symbol? id) (hash-has-key? bindings id)) "unknown reference: ~a" id)
    (define item (hash-ref bindings id))
    (need (memq (hash-ref item 'type) kinds) "wrong reference kind for ~a; expected ~a" id kinds)
    item)
  (define (put! id item)
    (need (and (symbol? id) (not (eq? id '?))) "invalid identifier: ~a" id)
    (need (and (not (hash-has-key? bindings id)) (not (memq id query-names))) "duplicate name: ~a" id)
    (hash-set! bindings id (hash-set item 'id id)))
  (define (dim d) (get d '(dimension)))
  (define (nominal? d) (eq? (hash-ref (dim d) 'structure) 'nominal))
  (define (full d) (hash-ref (dim d) 'range))
  (define (merge-intervals xs)
    (reverse
     (for/fold ([acc '()]) ([p (sort xs < #:key car)])
       (match acc
         ['() (list p)]
         [(cons q rest) (if (<= (car p) (cadr q))
                           (cons (list (car q) (max (cadr q) (cadr p))) rest)
                           (cons p acc))]))))
  (define (intersection d a b)
    (if (nominal? d) (filter (lambda (x) (member x b)) a)
        (merge-intervals
         (for*/list ([p a] [q b] #:when (<= (max (car p) (car q)) (min (cadr p) (cadr q))))
           (list (max (car p) (car q)) (min (cadr p) (cadr q)))))))
  (define (contains? d support value)
    (if (nominal? d) (and (member value support) #t)
        (for/or ([p support]) (<= (car p) value (cadr p)))))
  (define (support d expression)
    (define spec (dim d))
    (define structure (hash-ref spec 'structure))
    (define (numeric-value v)
      (need (and (finite? v) (not (nominal? d)) (contains? d (full d) v))
            "value ~a outside dimension ~a" v d)
      (if (and (eq? structure 'circle) (= v (hash-ref spec 'period))) 0 v))
    (match expression
      ['? (full d)]
      [`(empty) '()]
      [`(one ,v)
       (if (nominal? d)
           (begin (need (member v (full d)) "unknown nominal value ~a in ~a" v d) (list v))
           (let ([n (numeric-value v)]) (list (list n n))))]
      [`(set ,vs ...)
       (need (and (nominal? d) (unique? vs) (andmap (lambda (v) (member v (full d))) vs))
             "invalid nominal support for ~a" d)
       vs]
      [`(interval ,lo ,hi)
       (need (eq? structure 'linear) "interval requires a linear dimension: ~a" d)
       (numeric-value lo) (numeric-value hi)
       (need (<= lo hi) "reversed interval; use (empty) for inconsistency")
       (list (list lo hi))]
      [`(arc ,start ,end)
       (need (eq? structure 'circle) "arc requires a circular dimension: ~a" d)
       (define a (numeric-value start)) (define b (numeric-value end))
       (if (<= a b) (list (list a b)) (list (list 0 b) (list a (hash-ref spec 'period))))]
      [_ (fail "unsupported coordinate support: ~s" expression)]))
  (define (coordinates pairs)
    (define keys (map (lambda (p) (match p [`(,d ,_) d] [_ (fail "invalid coordinate: ~s" p)])) pairs))
    (need (unique? keys) "duplicate coordinates")
    (for/hash ([p pairs]) (values (car p) (support (car p) (cadr p)))))
  (define (universe) (for/hash ([d dimension-ids]) (values d (full d))))
  (define (fill coordinates)
    (for/fold ([b (universe)]) ([(d v) coordinates]) (hash-set b d v)))
  (define (empty-box? b) (for/or ([v (hash-values b)]) (null? v)))
  (define (box-intersection a b)
    (for/hash ([d dimension-ids]) (values d (intersection d (hash-ref a d) (hash-ref b d)))))
  (define (intersect-regions a b)
    (filter (lambda (box) (not (empty-box? box)))
            (for*/list ([x a] [y b]) (box-intersection x y))))
  (define (region expression)
    (match expression
      ['? #f]
      [(? symbol? id)
       (define b (hash-ref (get id '(property concept)) 'boxes))
       (need b "boundary unavailable for ~a; cannot compose it" id) b]
      [`(box ,pairs ...)
       (define b (fill (coordinates pairs)))
       (if (empty-box? b) '() (list b))]
      [`(and ,a ,b ,more ...)
       (for/fold ([r (known-region a)]) ([e (cons b more)]) (intersect-regions r (known-region e)))]
      [`(or ,a ,b ,more ...) (append-map known-region (cons a (cons b more)))]
      [`(project ,source ,domains ...)
       (need (unique? domains) "duplicate projection domains")
       (define kept (append-map (lambda (d) (hash-ref (get d '(domain)) 'dimensions)) domains))
       (for/list ([box (known-region source)])
         (for/hash ([d dimension-ids]) (values d (if (memq d kept) (hash-ref box d) (full d)))))]
      [_ (fail "unsupported region: ~s" expression)]))
  (define (known-region e)
    (define r (region e)) (need r "unknown boundary in region composition") r)
  (define (point-in? p boxes)
    (for/or ([b boxes])
      (for/and ([d dimension-ids]) (contains? d (hash-ref b d) (hash-ref p d)))))
  (define (representatives d possible regions)
    (if (nominal? d) possible
        (let* ([bounds (sort (remove-duplicates
                             (append (append-map identity possible)
                                     (append-map (lambda (b) (append-map identity (hash-ref b d))) regions))) <)]
               [midpoints (for/list ([a bounds] [b (cdr bounds)]) (/ (+ a b) 2))])
          (filter (lambda (v) (contains? d possible v)) (remove-duplicates (append bounds midpoints))))))
  (define (points box regions)
    (define choices (for/list ([d dimension-ids]) (representatives d (hash-ref box d) regions)))
    (need (<= (apply * (map length choices)) 100000) "exact partition exceeds 100000 representatives")
    (for/fold ([ps (list (hash))]) ([d dimension-ids] [vs choices])
      (for*/list ([p ps] [v vs]) (hash-set p d v))))
  (define (assess-values values boxes)
    (cond [(empty-box? values) (hash 'status 'inconsistent 'reason "no admissible completion")]
          [(not boxes) (hash 'status 'boundary-unavailable)]
          [else
           (define ps (points values boxes))
           (define inside (filter (lambda (p) (point-in? p boxes)) ps))
           (define outside (filter (lambda (p) (not (point-in? p boxes))) ps))
           (hash 'status (cond [(null? outside) 'included] [(null? inside) 'excluded] [else 'unresolved])
                 'partition-representatives (length ps)
                 'inside-witness (if (null? inside) 'none (car inside))
                 'outside-witness (if (null? outside) 'none (car outside)))]))
  (define (subset-result a b)
    (if (or (not a) (not b)) (hash 'status 'boundary-unavailable)
        (let ([counterexample
               (for*/first ([box a] [p (points box (append a b))] #:unless (point-in? p b)) p)])
          (hash 'status (if counterexample 'not-subset 'subset)
                'counterexample (or counterexample 'none)))))
  (define (ancestors c)
    (cons c (remove-duplicates (append-map ancestors (hash-ref (get c '(concept)) 'parents)))))
  (define (claim-path from to)
    (cond [(eq? from to) (list from)]
          [else (for/or ([parent (hash-ref (get from '(concept)) 'parents)])
                  (define path (claim-path parent to)) (and path (cons from path)))]))
  (define (singleton d v)
    (and (= (length v) 1)
         (if (nominal? d) (car v)
             (and (= (caar v) (cadar v)) (caar v)))))
  (define (distance-result a b context)
    (define av (hash-ref (get a '(instance prototype)) 'values))
    (define bv (hash-ref (get b '(instance prototype)) 'values))
    (define cx (get context '(context)))
    (define lacks-metric
      (filter (lambda (d) (or (nominal? d) (not (hash-ref (dim d) 'scale))
                             (eq? (hash-ref (get (hash-ref (dim d) 'domain) '(domain)) 'metric) 'none))) dimension-ids))
    (define partial (filter (lambda (d) (not (and (singleton d (hash-ref av d))
                                                (singleton d (hash-ref bv d))))) dimension-ids))
    (cond [(or (empty-box? av) (empty-box? bv)) (hash 'status 'inconsistent)]
          [(pair? lacks-metric) (hash 'status 'metric-unavailable 'dimensions lacks-metric)]
          [(pair? partial) (hash 'status 'unresolved 'reason "distance requires exact coordinates" 'dimensions partial)]
          [else
           (define contributions
             (for/list ([dom domain-ids])
               (define parts
                 (for/list ([d (hash-ref (get dom '(domain)) 'dimensions)])
                   (define delta (abs (- (singleton d (hash-ref av d)) (singleton d (hash-ref bv d)))))
                   (define gap (if (eq? (hash-ref (dim d) 'structure) 'circle)
                                   (min delta (- (hash-ref (dim d) 'period) delta)) delta))
                   (hash 'dimension d 'scaled-gap (/ gap (hash-ref (dim d) 'scale))
                         'weight (hash-ref (hash-ref cx 'dimension-weights) d))))
               (define within (sqrt (for/sum ([p parts]) (* (hash-ref p 'weight) (sqr (hash-ref p 'scaled-gap))))))
               (define weight (hash-ref (hash-ref cx 'domain-weights) dom))
               (hash 'domain dom 'within-distance within 'weight weight 'contribution (* weight within) 'dimensions parts)))
           (hash 'status 'computed 'distance (apply + (map (lambda (p) (hash-ref p 'contribution)) contributions))
                 'context context 'domains contributions)]))
  (define (expect-result iid property)
    (define inst (get iid '(instance)))
    (define prop (get property '(property)))
    (define obs (assess-values (hash-ref inst 'values) (hash-ref prop 'boxes)))
    (define cats (remove-duplicates (append-map ancestors (hash-ref inst 'claims))))
    (define rules (for/list ([c cats] #:when (hash-has-key? (hash-ref (get c '(concept)) 'typical) property))
                    (list c (hash-ref (hash-ref (get c '(concept)) 'typical) property))))
    (define winners (filter (lambda (r) (not (for/or ([other rules])
                                             (and (not (eq? (car r) (car other)))
                                                  (member (car r) (ancestors (car other))))))) rules))
    (define values (remove-duplicates (map cadr winners)))
    (define expected (if (= (length values) 1) (car values) 'unknown))
    (define observed (case (hash-ref obs 'status) [(included) 'yes] [(excluded) 'no] [else 'unknown]))
    (hash 'status (cond [(eq? (hash-ref obs 'status) 'inconsistent) 'inconsistent]
                        [(eq? expected 'unknown) 'unresolved]
                        [(eq? observed 'unknown) 'expected]
                        [(eq? expected observed) 'confirmed] [else 'defeated])
          'expected expected 'observed observed 'applicable-defaults rules 'specific-defaults winners
          'observation-assessment obs 'observations-unchanged #t))
  (define (query op)
    (match op
      [`(inspect ,id) (get id '(dimension domain space property concept instance prototype context))]
      [`(assess ,iid ,cid)
       (define inst (get iid '(instance))) (define cat (get cid '(property concept)))
       (hash-set* (assess-values (hash-ref inst 'values) (hash-ref cat 'boxes))
                  'instance iid 'category cid 'possible (hash-ref inst 'values))]
      [`(distance ,a ,b ,ctx) (distance-result a b ctx)]
      [`(subset ,a ,b) (subset-result (hash-ref (get a '(property concept)) 'boxes)
                                     (hash-ref (get b '(property concept)) 'boxes))]
      [`(is-a ,iid ,cid)
       (get cid '(concept))
       (define inst (get iid '(instance)))
       (define path (for/or ([c (hash-ref inst 'claims)]) (claim-path c cid)))
       (hash 'status (if path 'included 'unresolved) 'path (or path 'none)
             'basis 'attributed-category-claims 'evidence (hash-ref inst 'evidence))]
      [`(expect ,iid ,prop) (expect-result iid prop)]
      [_ (fail "unsupported operation: ~s" op)]))
  (define (weights pairs expected)
    (need (and (andmap (lambda (p) (and (list? p) (= (length p) 2) (symbol? (car p))
                                      (positive-finite? (cadr p)))) pairs)
               (unique? (map car pairs)) (set=? (list->set (map car pairs)) (list->set expected)))
          "weights must cover every required name once with a positive finite value")
    (make-immutable-hash (map (lambda (p) (cons (car p) (cadr p))) pairs)))
  (define (check-claims cs)
    (need (unique? cs) "duplicate category claims")
    (for ([c cs]) (get c '(concept))))
  (define (declaration clause)
    (need (not queries-started?) "declarations must precede queries")
    (match clause
      [`(version ,v)
       (need (and (not version-seen?) (equal? v grammar-version)) "expected version ~a exactly once" grammar-version)
       (set! version-seen? #t)]
      [`(evidence ,(? string? s))
       (need (and (not model-evidence) (non-empty-string? s)) "evidence must occur once and be nonempty")
       (set! model-evidence s)]
      [`(dimension ,id ,(? symbol? unit) ,structure ,scale ,(? string? interpretation))
       (need (not space-id) "dimensions must be declared before the space")
       (need (non-empty-string? interpretation) "dimension interpretation required")
       (need (or (eq? scale '?) (positive-finite? scale)) "scale must be positive or ?")
       (define base (hash 'type 'dimension 'unit unit 'scale (if (eq? scale '?) #f scale) 'interpretation interpretation))
       (define spec
         (match structure
           [`(linear ,lo ,hi)
            (need (and (finite? lo) (finite? hi) (< lo hi)) "linear dimension needs finite low < high")
            (hash-set* base 'structure 'linear 'range (list (list lo hi)))]
           [`(circle ,p)
            (need (positive-finite? p) "circle period must be positive")
            (hash-set* base 'structure 'circle 'range (list (list 0 p)) 'period p)]
           [`(nominal ,vs ...)
            (need (and (pair? vs) (andmap symbol? vs) (unique? vs) (eq? scale '?))
                  "nominal values must be distinct symbols; metric scale must be ?")
            (hash-set* base 'structure 'nominal 'range vs)]
           [_ (fail "unsupported dimension structure: ~s" structure)]))
       (put! id spec) (set! dimension-ids (append dimension-ids (list id)))]
      [`(domain ,id (dimensions ,ds ...) (metric ,metric) (basis ,(? string? basis)))
       (need (not space-id) "domains must precede the space")
       (need (and (pair? ds) (unique? ds) (memq metric '(none euclidean)) (non-empty-string? basis)) "invalid domain")
       (for ([d ds]) (need (not (hash-has-key? (dim d) 'domain)) "dimension ~a already belongs to a domain" d))
       (put! id (hash 'type 'domain 'dimensions ds 'metric metric 'basis basis))
       (for ([d ds]) (hash-set! bindings d (hash-set (dim d) 'domain id)))
       (set! domain-ids (append domain-ids (list id)))]
      [`(space ,id ,ds ...)
       (need (and (not space-id) (pair? ds) (unique? ds)
                  (set=? (list->set ds) (list->set domain-ids))
                  (andmap (lambda (d) (hash-has-key? (dim d) 'domain)) dimension-ids))
             "one space must include all domains; all dimensions must be assigned")
       (put! id (hash 'type 'space 'domains ds 'admissibility 'product)) (set! space-id id)]
      [`(property ,id ,dom (box ,pairs ...))
       (need space-id "declare the space before properties")
       (define ds (hash-ref (get dom '(domain)) 'dimensions))
       (define cs (coordinates pairs))
       (need (andmap (lambda (d) (memq d ds)) (hash-keys cs)) "property ~a crosses domain ~a" id dom)
       (put! id (hash 'type 'property 'domain dom 'space space-id 'boxes (region `(box ,@pairs))))]
      [`(concept ,id ,category ,boundary (parents ,ps ...) (typical ,defaults ...))
       (need (and space-id (memq category '(kind class)) (unique? ps)) "invalid concept header")
       (define boxes (region boundary))
       (for ([p ps])
         (define parent (get p '(concept)))
         (when (and boxes (hash-ref parent 'boxes))
           (need (eq? (hash-ref (subset-result boxes (hash-ref parent 'boxes)) 'status) 'subset)
                 "child region ~a is not included in parent ~a" id p)))
       (define keys (for/list ([rule defaults])
                      (match rule [`(,p ,v) (get p '(property)) (need (memq v '(yes no)) "invalid default polarity") p]
                        [_ (fail "invalid typical property: ~s" rule)])))
       (need (unique? keys) "duplicate typical property")
       (put! id (hash 'type 'concept 'category category 'space space-id 'boxes boxes 'parents ps
                      'typical (make-immutable-hash (map (lambda (r) (cons (car r) (cadr r))) defaults))))]
      [`(derive ,id ,expression)
       (need space-id "declare the space before a derived class")
       (put! id (hash 'type 'concept 'category 'class 'space space-id 'boxes (known-region expression)
                      'parents '() 'typical (hash) 'derivation expression))]
      [`(instance ,id (about ,(? string? referent) ,(? string? time) ,(? string? source))
                  (claims ,cs ...) (values ,pairs ...))
       (need space-id "declare the space before instances") (check-claims cs)
       (need (andmap non-empty-string? (list referent time source)) "instance attribution must be nonempty")
       (put! id (hash 'type 'instance 'space space-id 'referent referent 'time time 'evidence (list source)
                      'claims cs 'values (fill (coordinates pairs))))]
      [`(prototype ,id ,cid (values ,pairs ...))
       (define cat (get cid '(concept)))
       (define vals (fill (coordinates pairs)))
       (for ([(d v) (coordinates pairs)]) (need (singleton d v) "supplied prototype coordinates must be singleton"))
       (need (not (eq? (hash-ref (assess-values vals (hash-ref cat 'boxes)) 'status) 'excluded))
             "prototype contradicts its declared concept boundary")
       (put! id (hash 'type 'prototype 'space space-id 'concept cid 'values vals))]
      [`(context ,id (domain-weights ,dws ...) (dimension-weights ,ws ...))
       (need space-id "declare the space before a context")
       (define dw (weights dws domain-ids)) (define w (weights ws dimension-ids))
       (for ([d domain-ids])
         (need (< (abs (- (for/sum ([x (hash-ref (get d '(domain)) 'dimensions)]) (hash-ref w x)) 1)) 1e-10)
               "dimension weights must sum to one within domain ~a" d))
       (put! id (hash 'type 'context 'domain-weights dw 'dimension-weights w))]
      [`(revise ,id ,original (evidence ,(? string? source)) (claims ,cs ...) (values ,pairs ...))
       (define old (get original '(instance))) (check-claims cs)
       (need (non-empty-string? source) "revision evidence required")
       (define extra (coordinates pairs))
       (define vals (for/fold ([v (hash-ref old 'values)]) ([(d s) extra])
                      (hash-set v d (intersection d (hash-ref v d) s))))
       (put! id (hash-set* old 'values vals 'claims (remove-duplicates (append (hash-ref old 'claims) cs))
                           'evidence (append (hash-ref old 'evidence) (list source)) 'revises original))]
      [_ (fail "unsupported declaration: ~s" clause)]))
  (match datum
    [`(concept-model ,(? symbol? id) ,clauses ...)
     (for ([c clauses])
       (match c
         [`(query ,qid ,operation)
          (set! queries-started? #t)
          (need (and (symbol? qid) (not (memq qid query-names)) (not (hash-has-key? bindings qid))) "duplicate/invalid query name")
          (set! query-names (cons qid query-names))
          (set! queries (append queries (list (hash 'id qid 'operation operation 'result (query operation)))))]
         [_ (declaration c)]))
     (need (and version-seen? model-evidence space-id) "model requires version, evidence, and space")
     (hash 'status 'ok 'model id 'version grammar-version 'evidence model-evidence 'queries queries)]
    [_ (fail "expected (concept-model ID ...)")]))
