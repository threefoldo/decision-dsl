#lang racket/base
;; Run one decision program (grammar search-v0.1) from stdin; print what it concludes as JSON.
;; Files named in (events from FILE ...) are read relative to the current directory.
(require json (file "search.rkt"))
(with-handlers ([exn:fail? (lambda (e) (write-json (hasheq 'status "rejected" 'reason (exn-message e))) (newline) (exit 1))])
  (write-json (run-program (read)))
  (newline))
