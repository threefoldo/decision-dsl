#lang racket/base
;; Read-only adapter for the pinned v0.6 runtime. Exposes inferred atoms and
;; their direct proof premises without installing a diagnostic choice rule.+;; Usage: racket evaluate-concepts.rkt SEARCH.RKT PROGRAM.DSL RUNTIME-ROOT
(require json)
(define argv (current-command-line-arguments))
(unless (= (vector-length argv) 3)
  (error 'evaluate-concepts "expected SEARCH.RKT PROGRAM.DSL RUNTIME-ROOT"))
(define runtime (vector-ref argv 0))
(define path (vector-ref argv 1))
(define root (vector-ref argv 2))
(dynamic-require `(file ,runtime) #f)
(define ns (module->namespace `(file ,runtime)))
(define expression
  `(let* ([form (call-with-input-file ,path read)]
          [L (load-library (clause-value form 'uses) ,root)])
     (define-values (options option-facts facts targets approvals because-of said-statements)
       (parse-program form L))
     (define-values (true-facts choices blocks)
       (parameterize ([current-turns
                       (for/hash ([f facts] #:when (base-truth f))
                         (values (base-atom f) (base-turn f)))])
         (search L (map car options) option-facts facts)))
     (for*/list ([(a ds) true-facts] #:unless (eq? ds 'base) [d ds])
       (hasheq 'candidate (symbol->string (rule-name (firing-rule d)))
               'atom (format "~s" a)
               'bindings (for/hash ([(k v) (firing-b d)])
                           (values k (format "~s" v)))
               'premises (map (lambda (p) (format "~s" p)) (firing-premises d))))))
(write-json (parameterize ([current-namespace ns]) (eval expression)))
(newline)
