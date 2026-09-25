#lang racket
(require json "core.rkt")
(with-handlers ([exn:fail? (lambda (e)
                           (write-json (hash 'status "rejected" 'reason (exn-message e)))
                           (newline) (exit 1))])
  (write-json (json-value (run-model (read-model))))
  (newline))
