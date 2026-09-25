#lang racket
;; Source acquisition/serialization only; all semantic checks run in the shared Racket DSL.
;; This module never opens the answer holdout, selection audit, or original target source.
(require json racket/runtime-path racket/pretty file/sha1
         (file "../../lib/representation/decision-v0.2/core.rkt"))
(provide apply-samples source-files schema-from-sources case->model audit-case)
(define-runtime-path root "../..")
(define corpus (build-path root "corpus/R01/round-01"))
(define output (build-path root "corpus/decision-v0.2"))
(define (read-json-file path) (call-with-input-file path read-json))
(define (relative path) (path->string (find-relative-path (simplify-path root) (simplify-path path))))
(define (digest path) (call-with-input-file path (lambda (in) (bytes->hex-string (sha256-bytes in)))))
(define source-files
  (sort (for/list ([p (in-directory (build-path corpus "cases"))]
                   #:when (regexp-match? #rx"/P[0-9]+[.]json$" (path->string p))) p) path<?))
(define question-path (build-path root "learning/notebooks/decision-dsl/data/satfin-question.json"))
(define (attrs c) (hash-ref (hash-ref c 'recorded_background) 'attributes))
(define (field-id field) (string->symbol (format "observed-~a" field)))
;; Ordering is stated separately from source coding. Category numbers are never measurements.
(define orders
  (hash 'age '< 'educ '< 'degree '< 'childs '< 'income16 '< 'hrs1 '< 'hrs2 '<
        'babies '< 'preteen '< 'teens '< 'joblose '> 'jobfind '> 'socfrend '> 'socrel '>
        'finalter '(2 3 1)))
(define measured-fields (hash 'age 'year 'childs 'child 'adults 'person 'hrs1 'hour 'hrs2 'hour))
(define (schema-from-sources cases question)
  (for/list ([field (sort (hash-keys (attrs (first cases))) symbol<?)])
    (define entries
      (remove-duplicates
       (for/list ([c cases] #:when (equal? (hash-ref (hash-ref (attrs c) field) 'status) "recorded"))
         (define a (hash-ref (attrs c) field))
         (list (hash-ref a 'raw_code) (hash-ref a 'display_value)))))
    (define ordering (hash-ref orders field #f))
    (define ordered
      (sort entries (lambda (a b)
        (cond [(list? ordering) (< (index-of ordering (first a)) (index-of ordering (first b)))]
              [(eq? ordering '>) (> (first a) (first b))]
              [else (< (first a) (first b))]))))
    (define unit (hash-ref measured-fields field #f))
    (define encoded
      (if unit
          (for/list ([entry ordered])
            (define magnitude (string->number (second entry)))
            (unless (and magnitude (real? magnitude) (>= magnitude 0))
              (error 'migration "A measured source label became censored or nonnumeric; review its interpretation: ~a" entry))
            (append entry (list `(value ,magnitude ,unit)))) ordered))
    `(dimension ,field ,(hash-ref (hash-ref question 'field_labels) field)
       (coded ,(if unit `(ratio (,unit 1 0)) (if ordering 'ordinal 'nominal)) (scope partial)
         (warrant ,(cond [unit "Recorded numeric source labels denote the reported count or duration in the declared unit; source codes alone do not supply magnitudes"]
                        [ordering
           "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic"
                        ] [else "Source labels identify distinct categories; neither numeric order nor distance is asserted"])) ,@encoded))))
(define (answer-dimension question)
  (define q (hash-ref question 'question))
  `(dimension satisfaction "Satisfaction with present family financial situation"
     (coded ordinal (scope partial) (warrant "Least to most satisfied according to the offered question labels; numeric codes are identifiers")
       ,@(reverse (map list (hash-ref q 'codes) (hash-ref q 'labels))))))
(define (case->model c process schema question)
  (define id (hash-ref c 'id))
  (define source (format "corpus/R01/round-01/cases/~a.json" id))
  (define attributes (attrs c))
  (define fields (sort (hash-keys attributes) symbol<?))
  (unless (equal? (hash-ref process 'id) id) (error 'migration "Process record identity mismatch"))
  (unless (null? (hash-ref (hash-ref process 'process) 'steps))
    (error 'migration "Source now contains process evidence; review it before claiming policy unknown"))
  (define observation-forms
    (for/list ([field fields])
      (define a (hash-ref attributes field))
      `(bind ,(field-id field)
         (observation ,field (source ,(format "~a#/recorded_background/attributes/~a" source field))
           ,(match (hash-ref a 'status)
              ["recorded" `(recorded ,(hash-ref a 'raw_code) ,(hash-ref a 'display_value))]
              ["missing" `(missing ,(hash-ref a 'missing_tag) ,(hash-ref a 'missing_label))]
              [_ (error 'migration "Unsupported source observation status")])))))
  `(decision-model ,(string->symbol id) (version "decision-v0.2")
     ,@schema ,(answer-dimension question) ,@observation-forms
     (bind profile (record (source ,source) ,@(for/list ([field fields]) `(,field ,(field-id field)))))
     (decision financial-answer
       (subject "family financial satisfaction")
       (question satfin (text ,(hash-ref (hash-ref question 'question) 'text))
         (source "learning/notebooks/decision-dsl/data/satfin-question.json#/question"))
       (entity respondent person "survey respondent")
       (information (about respondent) profile)
       (alternatives closed
         (option high (answer (category satisfaction 1)))
         (option middle (answer (category satisfaction 2)))
         (option low (answer (category satisfaction 3))))
       (policy unknown (basis ,(format "corpus/R01/round-01/process-records/~a.json: no source-grounded mapping from profile to SATFIN" id))))
     (query information (call information financial-answer))
     (query question (call question financial-answer))
     (query offered-answers (call alternatives financial-answer))
     (query income-category (call view profile (label income16)))
     (query income-order (call compare (call view profile (label income16)) (category income16 20)))
     (query income-ratio (call ratio (call view profile (label income16)) (category income16 20)))
     (query resolution (call resolve financial-answer))
     (query reported-choice (call occurrences financial-answer (label selected)))))
(define (query-result execution id)
  (hash-ref (findf (lambda (q) (equal? (hash-ref q 'id) id)) (hash-ref execution 'queries)) 'result))
(define (audit-case c execution)
  ;; Compare all fields to the source, including the full missingness record.
  (define info (hash-ref (query-result execution "information") 'value))
  (define values (hash-ref (hash-ref (first info) 'data) 'value))
  (unless (equal? (sort (hash-keys values) symbol<?) (sort (hash-keys (attrs c)) symbol<?))
    (error 'audit "Profile lost or added fields"))
  (for ([(field original) (attrs c)])
    (define represented (hash-ref values field))
    (define recovered (hash-remove (first (hash-ref represented 'provenance)) 'source))
    (unless (equal? (hash-ref represented 'interpretation) (symbol->string field))
      (error 'audit "Changed source field interpretation"))
    (unless (equal? recovered (make-immutable-hash (hash->list original)))
      (error 'audit "Changed source observation ~a/~a" (hash-ref c 'id) field))
    (when (equal? (hash-ref original 'status) "missing")
      (unless (equal? (hash-ref represented 'value) "?") (error 'audit "Missingness became a known category")))
    (when (equal? (hash-ref original 'status) "recorded")
      (define unit (hash-ref measured-fields field #f))
      (unless (if unit
                  (and (equal? (hash-ref represented 'value) (string->number (hash-ref original 'display_value)))
                       (equal? (hash-ref represented 'unit) (symbol->string unit))
                       (equal? (hash-ref represented 'role) "quantity"))
                  (equal? (hash-ref represented 'value)
                          (hash 'code (hash-ref original 'raw_code) 'label (hash-ref original 'display_value))))
        (error 'audit "Changed interpreted meaning of source field ~a" field))))
  (define resolution (hash-ref (query-result execution "resolution") 'value))
  (define cited-question (hash-ref (query-result execution "question") 'value))
  (unless (and (equal? (hash-ref cited-question 'id) (hash-ref (hash-ref c 'question) 'id))
               (equal? (hash-ref cited-question 'text)
                       (hash-ref (hash-ref (read-json-file question-path) 'question) 'text)))
    (error 'audit "Changed survey question identity or authoritative wording"))
  (define offered (hash-ref (query-result execution "offered-answers") 'value))
  (define q (hash-ref (read-json-file question-path) 'question))
  (unless (and (equal? (hash-ref offered 'scope) "closed")
               (equal? (map (lambda (o) (hash-ref (second (second (third o))) 'value)) (hash-ref offered 'options))
                       (map (lambda(code label)(hash 'code code 'label label)) (hash-ref q 'codes) (hash-ref q 'labels))))
    (error 'audit "Changed offered survey answer meanings"))
  (unless (and (equal? (hash-ref resolution 'status) "unresolved") (not (hash-ref resolution 'option))
               (not (hash-ref resolution 'adopted)) (not (hash-ref resolution 'occurred))
               (null? (hash-ref (query-result execution "reported-choice") 'value)))
    (error 'audit "Migration invented an answer, adoption, or occurrence"))
  (hash 'id (hash-ref c 'id) 'fields (hash-count values) 'source_roundtrip #t
        'resolution "unresolved" 'reported_choice "absent" 'reasoning_evidence "unavailable"))
(define (write-form path model)
  (call-with-output-file path #:exists 'truncate/replace
    (lambda (out) (parameterize ([pretty-print-columns 105]) (pretty-write model out)))))
(define (write-data path data)
  (call-with-output-file path #:exists 'truncate/replace (lambda (out) (write-json data out) (newline out))))
(define (apply-samples)
  (define cases (map read-json-file source-files))
  (unless (= (length cases) 30) (error 'migration "Source sample changed; review the declared migration scope"))
  (define question (read-json-file question-path))
  (define schema (schema-from-sources cases question))
  (define process-files
    (for/list ([c cases]) (build-path corpus "process-records" (string-append (hash-ref c 'id) ".json"))))
  (define processes (map read-json-file process-files))
  (define models (for/list ([c cases] [p processes]) (case->model c p schema question)))
  ;; First verify diverse source profiles (including missing income and top-coded children).
  ;; These are complete representations of available survey information, not complete human processes.
  (define pilot-ids '("P0000" "P0001" "P0009" "P0017" "P0034"))
  (define pilot-audit
    (for/list ([c cases] [m models] #:when (member (hash-ref c 'id) pilot-ids))
      (audit-case c (json-value (run-model m)))))
  (make-directory* (build-path output "survey"))
  (define audit
    (for/list ([c cases] [m models])
      (define result (json-value (run-model m)))
      (define reviewed (audit-case c result))
      (define id (hash-ref c 'id))
      (write-form (build-path output "survey" (string-append id ".dsl")) m)
      (write-data (build-path output "survey" (string-append id ".result.json")) result)
      reviewed))
  (define concepts-path (build-path root "learning/notebooks/decision-dsl/concepts-v0.2"))
  (make-directory* (build-path output "concepts"))
  (define concept-sources
    (sort (for/list ([p (in-directory concepts-path)] #:when (regexp-match? #rx"[.]concept$" (path->string p))) p) path<?))
  (define concept-audit
    (for/list ([p concept-sources])
      (define old (call-with-input-file p read-model))
      (define current `(decision-model ,(second old) (version "decision-v0.2") ,@(cdddr old)))
      (define name (path-replace-extension (file-name-from-path p) #".dsl"))
      (define result (json-value (run-model current)))
      (write-form (build-path output "concepts" name) current)
      (hash 'sample (path->string name) 'queries (length (hash-ref result 'queries)))))
  (define dependencies
    (append source-files process-files
      (list question-path (build-path root "learning/notebooks/decision-dsl/data/P0001-generated.json"))
      concept-sources))
  (define runtime-files
    (append
      (for/list ([p (in-directory (build-path root "lib/representation/decision-v0.2"))]
                 #:when (and (regexp-match? #rx"[.](rkt|md)$" (path->string p))
                             (not (regexp-match? #rx"tests[.]rkt$" (path->string p))))) p)
      (for/list ([name '("accounts.rkt" "spaces.rkt" "GRAMMAR.md")])
        (build-path root "lib/representation/concepts-v0.2" name))
      (list (build-path root "lib/representation/decision-choice-r10-candidate/signatures.rkt")
            (build-path root "lib/representation/run.rkt")
            (build-path root "data_processing/samples/apply_decision_v02.rkt"))))
  (define control-audit
    (for/list ([p (sort (directory-list (build-path output "controls") #:build? #t) path<?)]
               #:when (regexp-match? #rx"[.]dsl$" (path->string p)))
      (define result (json-value (run-model (call-with-input-file p read-model))))
      (hash 'sample (relative p) 'sha256 (digest p) 'kind "authored-control"
            'queries (length (hash-ref result 'queries)))))
  (define manifest
    (hash 'version "decision-v0.2" 'date "2026-09-20" 'survey_cases audit 'pilots pilot-audit
          'concepts concept-audit 'controls control-audit 'answers_read #f 'processes_recovered 0
          'scope "30 survey profiles with explicit policy gaps; nine concept specimens; four authored decision controls"
          'source_sha256 (for/hash ([p dependencies]) (values (string->symbol (relative p)) (digest p)))
          'runtime_sha256 (for/hash ([p runtime-files]) (values (string->symbol (relative p)) (digest p)))))
  (write-data (build-path output "manifest.json") manifest)
  (printf "Applied decision-v0.2: ~a survey cases, ~a fields, ~a concept specimens; all source-only resolutions remain unknown.\n"
          (length cases) (apply + (map (lambda (x) (hash-ref x 'fields)) audit)) (length concept-audit)))
(module+ main (apply-samples))
