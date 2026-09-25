#lang racket
;; Interpretation-owned operation accounts. The evaluator knows call, not hue or fruit.
(require json)
(provide (all-defined-out))

(struct interpretation (id kind description parameters operations) #:transparent)
(struct operand (meaning role value unit provenance) #:transparent)
(struct contract (requires laws effect preserves warrant implementation) #:transparent)
(struct answer (status value trace reason) #:transparent)
(struct exn:semantic exn:fail (status) #:transparent)
(define (fail status message)
  (raise (exn:semantic message (current-continuation-marks) status)))
(define (need ok message) (unless ok (fail 'invalid message)))
(define (contract-info c)
  (hash 'requires (contract-requires c) 'laws (contract-laws c)
        'effect (contract-effect c) 'preserves (contract-preserves c)
        'warrant (contract-warrant c)
        'implementation (if (contract-implementation c) 'available 'unimplemented)))
(define (op requires laws effect preserves implementation [warrant "stipulated mathematical account"])
  (contract requires laws effect preserves warrant implementation))
(define (same a b)
  (need (and (operand? b) (eq? (operand-meaning a) (operand-meaning b)))
        "Operands need the same interpreted quality; common units or storage types are insufficient."))
(define (known a)
  (need (operand? a) "Expected an interpreted operand.")
  (case (operand-value a)
    [(?) (fail 'unknown "The applicable value is unknown.")]
    [(na) (fail 'inapplicable "This quality does not apply in the given state.")]
    [(empty) (fail 'inconsistent "The possible-value set is empty.")]))
(define (role a expected)
  (need (eq? (operand-role a) expected) (format "Expected ~a, received ~a." expected (operand-role a))))
(define (finite-real? x) (and (real? x) (not (infinite? x)) (not (nan? x))))
(define (number-value a)
  (known a)
  (need (finite-real? (operand-value a)) "A known scalar is required; an interval is not a point.")
  (operand-value a))
(define (copy-value a value [unit (operand-unit a)] [new-role (operand-role a)])
  (operand (operand-meaning a) new-role value unit (operand-provenance a)))
(define (parameter a key) (hash-ref (interpretation-parameters (operand-meaning a)) key))
(define (unit-spec a [unit (operand-unit a)])
  (hash-ref (parameter a 'units) unit (lambda () (fail 'invalid (format "Unknown unit: ~a" unit)))))
(define (base a)
  (define u (unit-spec a))
  (+ (* (number-value a) (first u)) (if (eq? (operand-role a) 'point) (second u) 0)))
(define (from-base a x [unit (operand-unit a)] [new-role (operand-role a)])
  (define u (unit-spec a unit))
  (copy-value a (/ (- x (if (eq? new-role 'point) (second u) 0)) (first u)) unit new-role))
(define (normalize x period) (- x (* period (floor (/ x period)))))
(define (angular-offset a b)
  (same a b) (role a 'point) (role b 'point)
  (normalize (- (number-value b) (number-value a)) (parameter a 'period)))
(define (pairs->hash pairs)
  (need (and (list? pairs) (andmap (lambda (p) (and (list? p) (pair? p) (symbol? (first p)))) pairs))
        "Fields must be lists beginning with a symbolic identifier.")
  (need (= (length pairs) (length (remove-duplicates (map first pairs)))) "Duplicate field or unit.")
  (for/hash ([p pairs]) (values (first p) (rest p))))

;; These factories define reusable contracts, with implementations substitutable only
;; relative to their stated laws. No DSL form can inject an unchecked callback.
(define (dimension-account id description specification)
  (define-values (kind params methods)
    (match specification
      [(list 'nominal labels ...)
       (need (and (pair? labels) (andmap symbol? labels) (= (length labels) (length (remove-duplicates labels)))) "Nominal labels must be nonempty and distinct.")
       (values 'nominal (hash 'labels labels)
        (hash 'equal (op "Two known values of this quality" '(reflexive symmetric transitive)
                         'judgment '(quality-identity)
                         (lambda (a b) (same a b) (known a) (known b) (equal? (operand-value a) (operand-value b))))))]
      [(list 'ordinal labels ...)
       (need (and (pair? labels) (andmap symbol? labels) (= (length labels) (length (remove-duplicates labels)))) "Ordered labels must be nonempty and distinct.")
       (values 'ordinal (hash 'labels labels)
        (hash 'compare (op "Two known labels in the declared order" '(antisymmetry transitivity recoding-invariance)
                           'judgment '(order)
                           (lambda (a b) (same a b) (known a) (known b)
                             (define labels (parameter a 'labels))
                             (define d (- (index-of labels (operand-value a)) (index-of labels (operand-value b))))
                             (cond [(< d 0) 'less] [(> d 0) 'greater] [else 'equal])))))]
      [(list (and kind (or 'ordered 'measured)) lower upper unit)
       (need (and (andmap finite-real? (list lower upper)) (< lower upper) (symbol? unit)) "Ordered coordinates need increasing finite bounds and a unit label.")
       (define methods
        (hash 'compare (op "Two known coordinates of this quality inside its declared bounds"
                           '(antisymmetry transitivity monotone-recoding-invariance) 'judgment '(order)
                           (lambda (a b) (same a b) (role a 'value) (role b 'value)
                             (cond [(< (number-value a) (number-value b)) 'less]
                                   [(> (number-value a) (number-value b)) 'greater] [else 'equal])))))
       (values kind (hash 'lower lower 'upper upper 'unit unit)
        (if (eq? kind 'measured)
            (hash-set methods 'gap
              (op "Two known coordinates of the same explicitly stipulated interval-scale quality"
                  '(symmetry triangle-inequality translation-invariance) 'judgment '(measured-separation)
                  (lambda (a b) (same a b) (role a 'value) (role b 'value)
                    (copy-value a (abs (- (number-value a) (number-value b))) (operand-unit a) 'difference))))
            methods))]
      [(list 'angular period unit)
       (need (and (finite-real? period) (> period 0) (symbol? unit)) "Angular period must be positive with a unit label.")
       (values 'angular (hash 'period period 'unit unit)
        (hash
         'gap (op "Two known positions in this angular interpretation" '(symmetry rotation-invariance)
                  'judgment '(angular-separation)
                  (lambda (a b) (define d (angular-offset a b))
                    (copy-value a (min d (- (parameter a 'period) d)) (operand-unit a) 'difference)))
         'rotate (op "A position and a difference of this angular quality" '(identity composition gap-invariance)
                     'mathematical-transformation '(angular-separation-under-common-rotation)
                     (lambda (a d) (same a d) (role a 'point) (role d 'difference)
                       (copy-value a (normalize (+ (number-value a) (number-value d)) (parameter a 'period)))))
         'midpoint (op "Two known positions; retain both shortest-arc answers at antipodes"
                       '(rotation-equivariance antipodal-multiplicity) 'mathematical-construction '(shortest-arc-betweenness)
                       (lambda (a b)
                         (define d (angular-offset a b)) (define p (parameter a 'period))
                         (define (at x) (copy-value a (normalize (+ (number-value a) x) p)))
                         (if (= d (/ p 2))
                             (answer 'ambiguous (list (at (/ p 4)) (at (- (/ p 4)))) '() "Two shortest arcs; no selection convention is supplied.")
                             (at (/ (if (> d (/ p 2)) (- d p) d) 2)))))))]
      [(list (and kind (or 'affine 'ratio)) units ...)
       (define unit-table (pairs->hash units))
       (need (positive? (hash-count unit-table)) "At least one unit is required.")
       (for ([(u spec) unit-table])
         (need (and (symbol? u) (= (length spec) 2) (andmap finite-real? spec) (> (first spec) 0)
                    (or (eq? kind 'affine) (zero? (second spec))))
               "Units require positive scale and finite offset; ratio offsets must be zero."))
       (define common
         (hash
          'convert (op "Known scalar and declared target unit; retain position/difference distinction"
                       '(round-trip operation-commutation) 'representation-change '(interpreted-quantity role)
                       (lambda (a unit) (from-base a (base a) unit)))
          'difference (op "Two positions or quantities of the same quality" '(translation-invariance unit-equivariance)
                          'mathematical-construction '(quality-identity)
                          (lambda (a b) (same a b)
                            (role a (if (eq? kind 'affine) 'point 'quantity))
                            (role b (operand-role a))
                            (from-base a (- (base a) (base b)) (operand-unit a) 'difference)))
          'compare (op "Two known scalars of the same quality and role" '(antisymmetry transitivity unit-invariance)
                       'judgment '(order)
                       (lambda (a b) (same a b) (role b (operand-role a))
                         (cond [(< (base a) (base b)) 'less] [(> (base a) (base b)) 'greater] [else 'equal])))))
       (values kind (hash 'units unit-table)
        (if (eq? kind 'affine)
            (hash-set* common
             'shift (op "A position and a difference of this quality" '(shift-difference-inverse unit-equivariance)
                        'mathematical-transformation '(quality-identity)
                        (lambda (a d) (same a d) (role a 'point) (role d 'difference)
                          (from-base a (+ (base a) (base d)))))
             'interpolate (op "Two positions and a weight in [0,1]; not a mixing process"
                              '(endpoint-identity unit-equivariance) 'mathematical-construction '(affine-betweenness)
                              (lambda (a b weight) (same a b) (role a 'point) (role b 'point)
                                (need (and (finite-real? weight) (<= 0 weight 1)) "Interpolation weight must lie in [0,1].")
                                (from-base a (+ (* (- 1 weight) (base a)) (* weight (base b)))))))
            (hash-set common 'ratio
             (op "Two nonzero-denominator quantities of the same quality" '(unit-invariance)
                 'judgment '(dimensionless-ratio)
                 (lambda (a b) (same a b) (role a 'quantity) (role b 'quantity)
                   (need (not (zero? (base b))) "Ratio denominator cannot be zero.") (/ (base a) (base b)))))))]
      [_ (fail 'invalid "Unknown operation account; use nominal, ordinal, ordered, measured, angular, affine, or ratio.")]))
  (interpretation id kind description params methods))

(define (make-value meaning value [unit #f] [requested-role #f] [provenance '()])
  (define kind (interpretation-kind meaning))
  (need (member kind '(nominal ordinal ordered measured angular affine ratio)) "Values require a dimension's operation account.")
  (define p (interpretation-parameters meaning))
  (define r (or requested-role (case kind [(affine angular) 'point] [(ratio) 'quantity] [else 'value])))
  (need (member r (case kind [(affine angular) '(point difference)] [(ratio) '(quantity difference)] [else '(value)])) "Role not licensed by this account.")
  (define actual-unit (if (member kind '(angular ordered measured)) (hash-ref p 'unit) unit))
  (when (member kind '(angular ordered measured))
    (need (or (not unit) (eq? unit actual-unit)) "Undeclared coordinate representation."))
  (when (member kind '(affine ratio))
    (need (hash-has-key? (hash-ref p 'units) unit) "Supply a declared unit for this quantity."))
  (when (member kind '(nominal ordinal)) (need (not unit) "Labels have no unit."))
  (define v
    (cond [(member value '(? na empty)) value]
          [(member kind '(nominal ordinal))
           (need (member value (hash-ref p 'labels)) "Value is outside the declared labels.") value]
          [(list? value)
           (match value
             [(list 'interval lo hi)
              (need (and (member kind '(ratio affine)) (andmap finite-real? (list lo hi)) (<= lo hi)
                         (or (not (eq? kind 'ratio)) (eq? r 'difference) (>= lo 0))) "Invalid interval for this account.")
              value]
             [_ (fail 'invalid "Expected an interval, scalar, unknown, or inapplicable value.")])]
          [else (need (finite-real? value) "A finite scalar is required.")
                (when (member kind '(ordered measured)) (need (<= (hash-ref p 'lower) value (hash-ref p 'upper)) "Coordinate is outside its declared bounds."))
                (when (and (eq? kind 'ratio) (eq? r 'quantity)) (need (>= value 0) "This ratio quantity must be nonnegative."))
                (if (and (eq? kind 'angular) (eq? r 'point)) (normalize value (hash-ref p 'period)) value)]))
  (operand meaning r v actual-unit provenance))

(define (call-operation name arguments)
  (define dependency-trace (append-map (lambda (a) (if (answer? a) (answer-trace a) '())) arguments))
  (define failed (findf (lambda (a) (and (answer? a) (not (eq? (answer-status a) 'ok)))) arguments))
  (cond
    [failed (answer 'blocked #f dependency-trace (format "Operand is ~a: ~a" (answer-status failed) (answer-reason failed)))]
    [else
     (define values (map (lambda (a) (if (answer? a) (answer-value a) a)) arguments))
     (define provider (and (pair? values) (operand? (first values)) (operand-meaning (first values))))
     (define c (and provider (hash-ref (interpretation-operations provider) name #f)))
     (cond
       [(not c) (answer 'unsupported #f dependency-trace
                        (format "~a is not licensed by ~a." name (if provider (interpretation-id provider) 'uninterpreted-data)))]
       [else
        (define trace (append dependency-trace
                       (list (hash 'operation name 'interpretation (interpretation-id provider)
                                   'contract (contract-info c)
                                   'operand-provenance (append-map (lambda (v) (if (operand? v) (operand-provenance v) '())) values)))))
        (with-handlers ([exn:semantic? (lambda (e) (answer (exn:semantic-status e) #f trace (exn-message e)))])
          (unless (contract-implementation c) (fail 'unimplemented "Meaning declared; no implementation registered."))
          (need (procedure-arity-includes? (contract-implementation c) (length values)) "Wrong operand count for this operation.")
          (define result (apply (contract-implementation c) values))
          (if (answer? result)
              (answer (answer-status result) (answer-value result) (append trace (answer-trace result)) (answer-reason result))
              (answer 'ok result trace #f)))])]))
