#lang racket
(require (file "../concepts-v0.2/accounts.rkt"))
(provide coded-account make-coded-value make-observation make-record)

;; Codes identify categories; their integer storage does not supply arithmetic or order.
(define (coded-account id description order scope warrant entries)
  (define measurement? (and (list? order) (pair? order) (memq (car order) '(affine ratio))))
  (need (or measurement? (memq order '(nominal ordinal))) "Coded account requires nominal, ordinal, affine or ratio semantics.")
  (need (eq? scope 'partial) "This codebook constructor describes an explicitly partial vocabulary.")
  (for ([entry entries])
    (need (and (list? entry) (= (length entry) (if measurement? 3 2)) (exact-integer? (first entry))
               (string? (second entry))) "Codebook entry needs an integer code and its source label."))
  (need (= (length entries) (length (remove-duplicates (map first entries)))) "Duplicate source code.")
  (need (= (length entries) (length (remove-duplicates (map second entries)))) "Duplicate category label.")
  (define methods
    (hash 'equal
      (op "Known observations of this same coded quality" '(reflexive symmetric recoding-invariance)
          'judgment '(quality category-identity source-coding)
          (lambda (a b) (same a b) (role a 'value) (role b 'value) (known a) (known b)
            (equal? (operand-value a) (operand-value b))) warrant)))
  (cond
    [measurement?
     (define base (dimension-account id description order))
     (define m (struct-copy interpretation base
                 [parameters (hash-set* (interpretation-parameters base)
                              'entries entries 'scope scope 'warrant warrant 'encoding 'source-code
                              'source-unit (first (second order)))]))
     (for ([entry entries])
       (match (third entry)
         [(list 'value value (? symbol? unit)) (make-value m value unit)]
         [_ (fail 'invalid "A measured source category needs an explicit (value Magnitude Unit) mapping.")]))
     m]
    [else
     (interpretation id 'coded description (hash 'order order 'scope scope 'entries entries 'warrant warrant)
      (if (eq? order 'ordinal)
        (hash-set methods 'compare
          (op "Known categories in this explicitly declared semantic order; codes are not magnitudes"
              '(antisymmetry transitivity recoding-invariance) 'judgment '(category-order source-coding)
              (lambda (a b) (same a b) (role a 'value) (role b 'value) (known a) (known b)
                (define (rank v) (index-of (map first entries) (hash-ref (operand-value v) 'code)))
                (cond [(< (rank a) (rank b)) 'less] [(> (rank a) (rank b)) 'greater] [else 'equal])) warrant))
        methods))]))

(define (make-coded-value meaning code)
  (need (hash-has-key? (interpretation-parameters meaning) 'entries) "Category value needs a source codebook.")
  (define entry (assoc code (hash-ref (interpretation-parameters meaning) 'entries)))
  (need entry "Category code is outside this partial codebook.")
  (define provenance (list (hash 'source 'declared-codebook 'kind 'category-value)))
  (if (memq (interpretation-kind meaning) '(affine ratio))
      (match (third entry) [(list 'value v unit) (make-value meaning v unit #f provenance)])
      (operand meaning 'value (hash 'code code 'label (second entry)) #f provenance)))

(define (make-observation meaning source spec)
  (need (hash-has-key? (interpretation-parameters meaning) 'entries) "Observation needs a source codebook.")
  (define-values (interpreted provenance)
    (match spec
      [(list 'recorded (? exact-integer? code) (? string? label))
       (define entry (assoc code (hash-ref (interpretation-parameters meaning) 'entries)))
       (need (and entry (equal? (second entry) label))
             "Code and label must match this quality's declared codebook.")
       (values (make-coded-value meaning code)
               (hash 'status "recorded" 'raw_code code 'display_value label
                     'missing_tag 'null 'missing_label 'null))]
      [(list 'missing (? string? tag) (? string? label))
       (values (if (eq? (interpretation-kind meaning) 'coded)
                   (operand meaning 'value '? #f '())
                   (make-value meaning '? (hash-ref (interpretation-parameters meaning) 'source-unit)))
               (hash 'status "missing" 'raw_code 'null 'display_value "unknown"
                        'missing_tag tag 'missing_label label))]
      [_ (fail 'invalid "Use recorded code/label or missing tag/reason; missingness is never a category value.")]))
  (struct-copy operand interpreted [provenance (list (hash-set provenance 'source source))]))

;; A profile is a record of heterogeneous observations, not an asserted integral domain.
(define (make-record id source entries)
  (define fields
    (for/fold ([fields (hash)]) ([entry entries])
      (match entry
        [(list (? symbol? field) (? operand? value))
         (need (not (hash-has-key? fields field)) "Duplicate record field.")
         (hash-set fields field value)]
        [_ (fail 'invalid "Record fields require interpreted values.")])))
  (define meaning
    (interpretation id 'record "Attributed heterogeneous record; no integrality or inference between fields is stipulated"
      (hash 'fields (for/hash ([(k v) fields]) (values k (operand-meaning v))))
      (hash
       'view (op "An existing named field of this record" '(retained-quality-identity explicit-selection)
                 'abstraction '(selected-observation provenance)
                 (lambda (a field) (role a 'record)
                   (define value (hash-ref (operand-value a) field (lambda () (fail 'invalid "Unknown record field."))))
                   (struct-copy operand value [provenance (append (operand-provenance value)
                     (list (hash 'record id 'source source 'field field)))])))
       'fields (op "An attributed record" '(identity) 'inspection '(field-meanings provenance)
                   (lambda (a) (role a 'record) (operand-value a))))))
  (operand meaning 'record fields #f (list source)))
