#lang racket/base
;; Run a decision program (grammar search-v0.4) from stdin and print what it concludes as JSON.
;; Input: earlier (decision ...) programs, then the form to run: a (decision ...) to predict, or
;; (explain NAME (observed ...)) to search. Files named in (events from FILE ...) are read relative to the current directory.
(require json (file "search.rkt"))
(with-handlers ([exn:fail? (lambda (e) (write-json (hasheq 'status "rejected" 'reason (exn-message e))) (newline) (exit 1))])
  (define forms (let loop ([acc '()]) (define f (read)) (if (eof-object? f) (reverse acc) (loop (cons f acc)))))
  (write-json (run-forms forms))
  (newline))
