#lang racket/base
;; Runs one DSL program for the Foundation v2.4 notebooks and prints the search result as JSON.
;; Input on stdin: zero or more earlier (problem ...) forms, then the form to run: a (problem ...) or
;; a (variant BASE edit ...). A problem names its rule library with (library NAME), read from
;; library-NAME.dsl next to this file.
(require json racket/list racket/runtime-path (file "search-sketch.rkt"))
(define-runtime-path here ".")

(define (library-of problem)
  (define lib (for/or ([c problem]) (and (pair? c) (eq? (car c) 'library) (cadr c))))
  (unless lib (error 'run "problem ~a names no (library NAME)" (cadr problem)))
  (read-library (build-path here (format "library-~a.dsl" lib))))

(with-handlers ([exn:fail? (lambda (e) (write-json (hasheq 'status "rejected" 'reason (exn-message e))) (newline) (exit 1))])
  (define forms (let loop ([acc '()]) (define f (read)) (if (eof-object? f) (reverse acc) (loop (cons f acc)))))
  (when (null? forms) (error 'run "no program given"))
  (define problems (for/hasheq ([f (drop-right forms 1)] #:when (eq? (car f) 'problem)) (values (cadr f) f)))
  (define target (last forms))
  (define problem
    (case (car target)
      [(problem) target]
      [(variant) (apply-variant (hash-ref problems (cadr target) (lambda () (error 'run "unknown base problem ~a" (cadr target))))
                                target)]
      [else (error 'run "expected (problem ...) or (variant ...), got ~a" (car target))]))
  (write-json (result->jsexpr (search (load-space problem (library-of problem)))))
  (newline))
