#lang racket
(require json "core.rkt")
(with-handlers ([exn:fail? (lambda (e) (write-json (hash 'status "rejected" 'reason (exn-message e))) (newline))])
  (write-json (json-value (run-model (read-model))))
  (newline))
