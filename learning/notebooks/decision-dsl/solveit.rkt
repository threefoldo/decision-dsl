#lang racket/base

;; Racket-native SolveIt-style dialogue support for IRacket notebooks.
;;
;; A prompt reads the saved notebook, renders every cell above its own question, and asks the
;; read-only Claude CLI.  The answer may be persisted as the next code, Markdown, or raw cell.
;; Generated cells are never executed automatically.  Set SOLVEIT_OFFLINE to validate notebooks
;; without an external request or a notebook mutation.

(require json
         racket/file
         racket/format
         racket/list
         racket/path
         racket/port
         racket/string
         racket/system)

(provide solveit-init!
         solveit-default-cell!
         solveit-context
         solveit-insert-response!
         %%prompt
         %%note
         %%raw)

(define notebook-path (make-parameter #f))
(define default-cell-type (make-parameter 'markdown))
(define context-budget 26000)
(define output-budget 1500)
(define cell-types '(code raw markdown))

(define (check-cell-type who cell-type)
  (unless (memq cell-type cell-types)
    (raise-argument-error who "(or/c 'code 'raw 'markdown)" cell-type))
  cell-type)

(define (solveit-default-cell! cell-type)
  (default-cell-type (check-cell-type 'solveit-default-cell! cell-type))
  (void))

(define (solveit-init! path #:cell [cell-type 'markdown])
  (define resolved (simplify-path (path->complete-path path)))
  (unless (file-exists? resolved)
    (error 'solveit-init! "notebook does not exist: ~a" resolved))
  (notebook-path resolved)
  (solveit-default-cell! cell-type)
  (printf "SolveIt ready: ~a (default response: ~a)\n"
          (path->string (file-name-from-path resolved))
          cell-type)
  (void))

(define (source->string source)
  (cond
    [(string? source) source]
    [(list? source) (apply string-append source)]
    [else (~a source)]))

(define (cell-source cell)
  (source->string (hash-ref cell 'source "")))

(define (output->string output)
  (define kind (hash-ref output 'output_type ""))
  (cond
    [(string=? kind "stream") (source->string (hash-ref output 'text ""))]
    [(member kind '("execute_result" "display_data"))
     (define data (hash-ref output 'data (hasheq)))
     (cond
       [(hash-has-key? data 'text/markdown) (source->string (hash-ref data 'text/markdown))]
       [(hash-has-key? data 'text/plain) (source->string (hash-ref data 'text/plain))]
       [else ""])]
    [(string=? kind "error")
     (string-append "ERROR: " (hash-ref output 'ename "unknown"))]
    [else ""]))

(define (trim-output text)
  (if (> (string-length text) output-budget)
      (string-append (substring text 0 output-budget) "\n...[truncated]")
      text))

(define (render-cell cell index)
  (define kind (hash-ref cell 'cell_type ""))
  (define source (string-trim (cell-source cell)))
  (cond
    [(string=? kind "markdown") (format "[cell ~a · note]\n~a" index source)]
    [(string=? kind "raw") (format "[cell ~a · raw]\n~a" index source)]
    [(string=? kind "code")
     (define output-text
       (string-trim
        (string-join
         (filter (lambda (text) (not (string=? text "")))
                 (map output->string (hash-ref cell 'outputs '())))
         "\n")))
     (string-append
      (format "[cell ~a · code]\n```racket\n~a\n```" index source)
      (if (string=? output-text "")
          ""
          (format "\noutput:\n```\n~a\n```" (trim-output output-text))))]
    [else ""]))

(define (read-notebook)
  (define path (notebook-path))
  (unless path
    (error 'solveit-context "call solveit-init! before asking a question"))
  (call-with-input-file path read-json))

(define (read-cells)
  (hash-ref (read-notebook) 'cells '()))

(define (prompt-cell? cell question)
  (define source (cell-source cell))
  (and (string=? (hash-ref cell 'cell_type "") "code")
       (string-contains? source "%%prompt")
       (string-contains? source question)))

(define (question-index cells question)
  (for/fold ([match #f]) ([cell (in-list cells)] [index (in-naturals)])
    (if (prompt-cell? cell question) index match)))

(define (cells-before-question cells question)
  (define index (question-index cells question))
  (take cells (if index index (length cells))))

(define (render-context cells)
  (define rendered
    (string-join
     (filter (lambda (text) (not (string=? text "")))
             (for/list ([cell (in-list cells)] [index (in-naturals 1)])
               (render-cell cell index)))
     "\n\n"))
  (if (> (string-length rendered) context-budget)
      (string-append "...[earlier cells trimmed]\n\n"
                     (substring rendered (- (string-length rendered) context-budget)))
      rendered))

(define (solveit-context [question #f])
  (define cells (read-cells))
  (render-context (if question (cells-before-question cells question) cells)))

(define preamble
  (string-append
   "You are a study partner inside an executable Racket notebook for a decision-process DSL. "
   "Every saved cell above the question is notebook context. Explain the represented program, "
   "state transition, probability distribution, and trace precisely. Distinguish source-defined "
   "semantics from interpretation, and do not invent psychological constructs. You may read "
   "repository files for grounding, but you must not modify them. Answer the final question "
   "concisely and cite a repository path when you inspect one."))

(define (response-instruction cell-type)
  (case cell-type
    [(code)
     (string-append
      "The response will become an unexecuted Racket code cell. Return only executable Racket "
      "forms, with no Markdown fence and no prose outside comments.")]
    [(markdown)
     "The response will become a Markdown cell. Return concise Markdown, not a fenced document."]
    [(raw)
     (string-append
      "The response will become a raw notebook cell. Return only the requested literal text, "
      "without a Markdown fence.")]))

(define (repository-root)
  (define base
    (if (notebook-path)
        (path-only (notebook-path))
        (current-directory)))
  (simplify-path (build-path base 'up 'up 'up)))

(define (ask-cli payload)
  (define executable (find-executable-path "claude"))
  (unless executable (error '%%prompt "claude executable is not available"))
  (parameterize ([current-directory (repository-root)])
    (define-values (process stdout stdin stderr)
      (subprocess #f #f #f executable
                  "-p" payload
                  "--permission-mode" "plan"
                  "--allowedTools" "Read" "Grep" "Glob"))
    (close-output-port stdin)
    (define answer (port->string stdout))
    (define error-text (port->string stderr))
    (subprocess-wait process)
    (unless (zero? (subprocess-status process))
      (error '%%prompt "Claude CLI failed: ~a" (string-trim error-text)))
    (string-trim answer)))

(define (strip-code-fence text)
  (define lines (string-split (string-trim text) "\n" #:trim? #f))
  (define fenced?
    (and (>= (length lines) 2)
         (regexp-match? #px"^```(?:racket|scheme)?[[:space:]]*$" (first lines))
         (regexp-match? #px"^```[[:space:]]*$" (last lines))))
  (string-trim
   (if fenced?
       (string-join (drop-right (rest lines) 1) "\n")
       text)))

(define (normalize-response text cell-type)
  (case cell-type
    [(code) (strip-code-fence text)]
    [(markdown) (string-trim text)]
    [(raw) text]))

(define (managed-response? cell prompt-id)
  (define metadata (hash-ref cell 'metadata (hasheq)))
  (define solveit (and (hash? metadata) (hash-ref metadata 'solveit #f)))
  (and (hash? solveit)
       (equal? (hash-ref solveit 'role #f) "response")
       (equal? (hash-ref solveit 'prompt_id #f) prompt-id)))

(define (fresh-response-id cells prompt-id)
  (define occupied
    (for/list ([cell (in-list cells)]) (hash-ref cell 'id #f)))
  (define stem
    (let ([candidate (format "solveit-~a" prompt-id)])
      (if (> (string-length candidate) 56)
          (substring candidate 0 56)
          candidate)))
  (let loop ([suffix 0])
    (define candidate
      (if (zero? suffix) stem (format "~a-~a" stem suffix)))
    (if (member candidate occupied) (loop (add1 suffix)) candidate)))

(define (response-cell cell-type content id prompt-id [old-cell #f])
  (define prior-metadata
    (if old-cell (hash-ref old-cell 'metadata (hasheq)) (hasheq)))
  (define metadata
    (hash-set prior-metadata
              'solveit
              (hasheq 'role "response"
                      'prompt_id prompt-id
                      'generated #t
                      'cell_type (symbol->string cell-type))))
  (define common
    (hasheq 'cell_type (symbol->string cell-type)
            'id id
            'metadata metadata
            'source content))
  (if (eq? cell-type 'code)
      (hash-set* common
                 'execution_count (json-null)
                 'outputs '())
      common))

(define (upsert-response notebook question content cell-type)
  (define cells (hash-ref notebook 'cells '()))
  (define index (question-index cells question))
  (unless index
    (error 'solveit-insert-response!
           "could not find the current %%prompt cell in the saved notebook"))
  (define prompt-cell (list-ref cells index))
  (define prompt-id (hash-ref prompt-cell 'id (format "cell-~a" index)))
  (define next-index (add1 index))
  (define old-response
    (and (< next-index (length cells))
         (let ([candidate (list-ref cells next-index)])
           (and (managed-response? candidate prompt-id) candidate))))
  (define response-id
    (if old-response
        (hash-ref old-response 'id)
        (fresh-response-id cells prompt-id)))
  (define new-response
    (response-cell cell-type content response-id prompt-id old-response))
  (define new-cells
    (append (take cells next-index)
            (list new-response)
            (drop cells (if old-response (add1 next-index) next-index))))
  (values (hash-set notebook 'cells new-cells) response-id (and old-response #t)))

(define (write-notebook! notebook)
  (define path (notebook-path))
  (define directory (path-only path))
  (define temporary (make-temporary-file "solveit-~a.ipynb" #f directory))
  ;; The one-argument form returns a symbolic permission list, while the setter below accepts
  ;; numeric permission bits.  Request bits explicitly so response insertion works on Racket 9.2.
  (define permissions (file-or-directory-permissions path 'bits))
  (with-handlers ([exn:fail?
                   (lambda (failure)
                     (when (file-exists? temporary) (delete-file temporary))
                     (raise failure))])
    (call-with-output-file temporary
      #:exists 'truncate/replace
      (lambda (out)
        (write-json notebook out)
        (newline out)))
    (file-or-directory-permissions temporary permissions)
    (rename-file-or-directory temporary path #t)))

(define (solveit-insert-response! question content
                                   #:cell [cell-type (default-cell-type)])
  (check-cell-type 'solveit-insert-response! cell-type)
  (define-values (notebook response-id replaced?)
    (upsert-response (read-notebook)
                     question
                     (normalize-response content cell-type)
                     cell-type))
  (write-notebook! notebook)
  (values response-id replaced?))

(define (%%prompt question
                   #:cell [cell-type (default-cell-type)]
                   #:insert? [insert? #t])
  (unless (and (string? question) (not (string=? (string-trim question) "")))
    (raise-argument-error '%%prompt "nonempty string?" question))
  (check-cell-type '%%prompt cell-type)
  (define context (solveit-context question))
  (cond
    [(getenv "SOLVEIT_OFFLINE")
     (printf "SolveIt question [offline validation; rerun without SOLVEIT_OFFLINE]:\n~a\n"
             question)
     (printf "Context captured: ~a characters; target cell: ~a\n"
             (string-length context)
             cell-type)]
    [else
     (define payload
       (string-append preamble
                      "\n\n=== NOTEBOOK CONTEXT ===\n"
                      context
                      "\n\n=== QUESTION ===\n"
                      question
                      "\n\n=== RESPONSE FORMAT ===\n"
                      (response-instruction cell-type)))
     (define answer (normalize-response (ask-cli payload) cell-type))
     (displayln answer)
     (when insert?
       (define-values (response-id replaced?)
         (solveit-insert-response! question answer #:cell cell-type))
       (printf "\nSolveIt ~a ~a cell ~a after the prompt. "
               (if replaced? "updated" "inserted")
               cell-type
               response-id)
       (displayln "Reload the notebook if the new cell is not yet visible."))])
  (void))

(define (%%note text)
  (displayln text)
  (void))

(define (%%raw text)
  (printf "```\n~a\n```\n" text)
  (void))

(module+ test
  (require rackunit)

  (define prompt
    (hasheq 'cell_type "code"
            'execution_count (json-null)
            'id "question"
            'metadata (hasheq)
            'outputs '()
            'source "(%%prompt \"Write the choice expression.\")"))
  (define human-note
    (hasheq 'cell_type "markdown"
            'id "human"
            'metadata (hasheq)
            'source "Do not overwrite me."))
  (define fixture
    (hasheq 'cells (list prompt human-note)
            'metadata (hasheq)
            'nbformat 4
            'nbformat_minor 5))

  (define-values (with-code code-id replaced-code?)
    (upsert-response fixture
                     "Write the choice expression."
                     "(choose 'buy)"
                     'code))
  (define code-cell (second (hash-ref with-code 'cells)))
  (check-false replaced-code?)
  (check-equal? (hash-ref code-cell 'cell_type) "code")
  (check-equal? (hash-ref code-cell 'source) "(choose 'buy)")
  (check-equal? (hash-ref (third (hash-ref with-code 'cells)) 'id) "human")
  (check-true (managed-response? code-cell "question"))

  (define-values (with-markdown markdown-id replaced-markdown?)
    (upsert-response with-code
                     "Write the choice expression."
                     "The choice is **buy**."
                     'markdown))
  (define markdown-cell (second (hash-ref with-markdown 'cells)))
  (check-true replaced-markdown?)
  (check-equal? markdown-id code-id)
  (check-equal? (length (hash-ref with-markdown 'cells)) 3)
  (check-equal? (hash-ref markdown-cell 'cell_type) "markdown")

  (define-values (with-raw raw-id replaced-raw?)
    (upsert-response with-markdown
                     "Write the choice expression."
                     "literal fixture"
                     'raw))
  (define raw-cell (second (hash-ref with-raw 'cells)))
  (check-true replaced-raw?)
  (check-equal? raw-id code-id)
  (check-equal? (hash-ref raw-cell 'cell_type) "raw")
  (check-equal? (hash-ref raw-cell 'source) "literal fixture")
  (check-exn exn:fail:contract?
             (lambda () (check-cell-type 'test 'prompt)))
  (check-equal? (strip-code-fence "```racket\n(+ 1 2)\n```") "(+ 1 2)")

  ;; Exercise the atomic filesystem write as well as the pure upsert logic.  Racket 9.2 returns a
  ;; symbolic list from the default permission getter, so this catches regressions in bit handling.
  (define temporary-notebook (make-temporary-file "solveit-test-~a.ipynb"))
  (dynamic-wind
    void
    (lambda ()
      (call-with-output-file temporary-notebook #:exists 'truncate/replace
        (lambda (out) (write-json fixture out) (newline out)))
      (file-or-directory-permissions temporary-notebook #o600)
      (solveit-init! temporary-notebook)
      (define-values (written-id written-replaced?)
        (solveit-insert-response! "Write the choice expression." "The answer."))
      (check-false written-replaced?)
      (check-equal? (file-or-directory-permissions temporary-notebook 'bits) #o600)
      (define written (call-with-input-file temporary-notebook read-json))
      (check-true
       (managed-response? (second (hash-ref written 'cells)) "question")))
    (lambda ()
      (when (file-exists? temporary-notebook)
        (delete-file temporary-notebook)))))
