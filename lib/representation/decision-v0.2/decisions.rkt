#lang racket
(require (file "../concepts-v0.2/accounts.rkt") (prefix-in c: "content.rkt"))
(provide make-decision)

;; Content is declarative. A policy is a separately attributed, ordered resolver.
;; evaluate is the closed DSL evaluator, never user-supplied host code.
(define (make-decision id clauses compile-content evaluate)
  (define policies (filter (lambda (c) (and (pair? c) (eq? (car c) 'policy))) clauses))
  (need (= (length policies) 1) "A decision requires exactly one policy, explicitly unknown when absent.")
  (define policy (first policies))
  (define information (filter (lambda (c) (and (pair? c) (eq? (car c) 'information))) clauses))
  (define questions (filter (lambda (c) (and (pair? c) (eq? (car c) 'question))) clauses))
  (need (<= (length questions) 1) "A decision can cite at most one question.")
  (define question
    (and (pair? questions)
      (match (first questions)
        [(list 'question (? symbol? name) (list 'text (? string? text)) (list 'source (? string? source)))
         (need (and (non-empty-string? text) (non-empty-string? source)) "Question wording and source cannot be empty.")
         (hash 'id name 'text text 'source source)]
        [_ (fail 'invalid "Question citation needs an identifier, exact text, and source.")])))
  (define content-clauses
    (filter (lambda (c) (and (not (eq? c policy)) (not (memq c information)) (not (memq c questions)))) clauses))
  (define content `(decision ,id ,@(map compile-content content-clauses)))
  (define model (c:parse-decision content))
  (define inputs
    (for/list ([item information])
      (match item
        [(list 'information (list 'about subject) expr)
         (define entity (c:term-of model subject))
         (need (and (list? entity) (eq? (car entity) 'entity)) "Information subject must be a local entity.")
         (define result (evaluate expr))
         (define value (if (answer? result)
                           (begin (need (eq? (answer-status result) 'ok) "Failed information input.") (answer-value result)) result))
         (need (operand? value) "Decision information must be interpreted.")
         (hash 'about entity 'data value)]
        [_ (fail 'invalid "Information requires (about LocalEntityID) and interpreted data.")])))
  (define alternatives (findf (lambda (c) (eq? (car c) 'alternatives)) content-clauses))
  (define option-ids (map second (cddr alternatives)))
  (define (option id)
    (need (memq id option-ids) "Policy target is not an alternative in this decision.")
    (c:term-of model id))
  (define (guard form)
    (match form
      [(list 'test expr expected)
       (need (or (boolean? expected) (memq expected '(less equal greater included excluded)))
             "A policy test compares a licensed boolean, ordering, or membership judgment.")
       ;; Evaluate pure expressions now to check every branch; resolution consumes only visited results.
       (define result (evaluate expr))
       (define r (if (answer? result) result (answer 'ok result '() #f)))
       (when (eq? (answer-status r) 'ok)
         (need (or (boolean? (answer-value r))
                   (memq (answer-value r) '(less equal greater included excluded unresolved inconsistent ?)))
               "A guard needs a judgment, not a coordinate, prediction, record, or prose.")
         (define actual (answer-value r))
         (unless (memq actual '(unresolved inconsistent ?))
           (need (cond [(boolean? actual) (boolean? expected)]
                       [(memq actual '(less equal greater)) (memq expected '(less equal greater))]
                       [else (memq expected '(included excluded))])
                 "Guard expectation has a different judgment type.")))
       (cons r expected)]
      [_ (fail 'invalid "Policy rule needs (test Expression ExpectedJudgment).")]))
  (define-values (basis rules fallback)
    (match policy
      [(list 'policy 'unknown (list 'basis (? string? source)))
       (values (hash 'status 'unknown 'source source) #f #f)]
      [(list 'policy (list 'basis (and status (or 'hypothesis 'reported)) (? string? source)) entries ...)
       (need (pair? entries) "An ordered policy requires rules and an explicit otherwise target.")
       (define fallback
         (match (last entries) [(list 'otherwise target) (option target) target]
           [_ (fail 'invalid "A known policy ends with (otherwise OptionID).")]))
       (define parsed
         (for/list ([entry (drop-right entries 1)])
           (match entry [(list 'rule (? symbol? name) test (list 'choose target))
                        (option target) (list name (guard test) target)]
             [_ (fail 'invalid "A rule has an identifier, test, and explicit choice target.")])))
       (need (pair? parsed) "A known policy requires at least one discriminating rule.")
       (need (= (length parsed) (length (remove-duplicates (map first parsed)))) "Duplicate policy rule.")
       (values (hash 'status status 'source source) parsed fallback)]
      [_ (fail 'invalid "Malformed policy or missing source attribution.")]))
  (define (resolution status chosen checks reason)
    (hash 'status status 'decision id 'option chosen 'meaning (if chosen (option chosen) #f)
          'policy basis 'checks checks 'reason reason 'adopted #f 'occurred #f))
  (define (resolve a)
    (role a 'decision)
    (if (not rules)
        (resolution 'unresolved #f '() "No source-grounded resolver is supplied.")
        (let loop ([remaining rules] [checks '()] [trace '()])
          (cond
            [(null? remaining) (answer 'ok (resolution 'resolved fallback checks #f) trace #f)]
            [else
             (match-define (list name (cons r expected) target) (car remaining))
             (define actual (answer-value r))
             (define history (append checks (list (hash 'rule name 'status (answer-status r)
                                                        'judgment actual 'expected expected))))
             (define traces (append trace (answer-trace r)))
             (cond
               [(or (memq (answer-status r) '(unknown ambiguous inapplicable inconsistent))
                    (and (eq? (answer-status r) 'ok) (memq actual '(unresolved inconsistent ?))))
                (answer 'ok (resolution 'unresolved #f history "An earlier guard is unresolved; later rules and otherwise are not selected.") traces #f)]
               [(not (eq? (answer-status r) 'ok)) (answer (answer-status r) #f traces (answer-reason r))]
               [(equal? actual expected) (answer 'ok (resolution 'resolved target history #f) traces #f)]
               [else (loop (cdr remaining) history traces)])]))))
  (define operations
    (hash
     'resolve (op "A declared decision with an attributed ordered policy, or an explicit policy gap"
                  '(ordered-first-match unknown-stops-resolution no-adoption-inference)
                  'decision-computation '(observations source-attribution world-state) resolve
                  "The program's explicit policy; no fitted or inferred human reasoning")
     'alternatives (op "A declared decision" '(scope-retention) 'inspection '(offered-meanings)
                       (lambda (a) (hash 'scope (second alternatives)
                                         'options (map option option-ids))))
     'information (op "A declared decision" '(subject-and-source-retention) 'inspection '(interpretations attribution)
                      (lambda (a) inputs))
     'question (op "A declared decision" '(source-retention) 'inspection '(question-wording attribution)
                   (lambda (a) question))
     'term (op "A decision and local definition identifier" '(scope-retention) 'inspection '(typed-roles)
               (lambda (a name) (c:term-of model name)))
     'contexts (op "A decision" '(no-belief-flattening) 'inspection '(attribution scope)
                   (lambda (a) (c:contexts-of model)))
     'occurrences (op "A decision and a declared content operator" '(outer-scope-only) 'inspection '(attribution roles)
                      (lambda (a operator) (c:occurrences-of model operator)))
     'evaluate (op "A decision and local content definition; only licensed mathematical/logical operations compute"
                   '(meaning-owned-arithmetic no-world-inference) 'judgment '(quality scope)
                   (lambda (a name) (c:evaluate-expression model `(ref ,name))))
     'probability (op "A decision, local exact distribution, and interpreted support value or truth"
                      '(exhaustive-mass no-inferred-prior) 'judgment '(support-identity)
                      (lambda (a name value)
                        (c:probability-of model name (if (operand? value) `(interpreted ,value) value))))
     'response (op "A decision, reported implementation commitment, and external cue truth"
                   '(commitment-not-occurrence) 'judgment '(agent goal response)
                   (lambda (a name truth) (c:response-for model name truth)))
     'intersect-time (op "A decision and one or more nonempty Allen relation sets"
                         '(commutative idempotent) 'knowledge-refinement '(temporal-possibilities)
                         (lambda (a first . rest) (apply c:interval-intersection first rest)))))
  (define meaning
    (interpretation id 'decision "A bounded choice with typed content and separately attributed resolution"
      (hash 'content content 'question question 'information inputs 'policy policy 'basis basis) operations))
  (operand meaning 'decision (hash 'subject (second (assoc 'subject content-clauses))
                                  'scope (second alternatives) 'options option-ids 'policy basis) #f (list basis)))
