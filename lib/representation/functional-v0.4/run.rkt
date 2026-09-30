#lang racket/base
;; Run one decision program (functional-v0.1) from stdin and print every chain it finds as JSON.
;; Libraries are read from ./library next to this file.
(require json racket/runtime-path (file "search.rkt"))
(define-runtime-path HERE ".")
(with-handlers ([exn:fail? (lambda (e) (write-json (hasheq 'status "rejected" 'reason (exn-message e))) (newline) (exit 1))])
  (define forms (let loop ([acc '()]) (define f (read)) (if (eof-object? f) (reverse acc) (loop (cons f acc)))))
  (unless (= 1 (length forms)) (error "expected exactly one (decision ...) form"))
  (write-json (run-program (car forms) HERE))
  (newline))
