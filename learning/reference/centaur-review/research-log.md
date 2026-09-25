# Research log — 21 September 2026

Scope: review the single paper named by the user, with implications for the existing Decision
DSL project. No general literature-survey quota, grammar migration or model-training experiment
was undertaken. The literature-research skill supplied the review workflow.

1. Located the supplied title in `learning/reference`, rather than directly in `learning`.
   Verified PDF metadata, DOI and 22-page extent. Reused this file rather than downloading a duplicate.
2. Extracted the PDF with `pdftotext -layout`. Read the main article, Methods and extended-data
   captions. Rendering was necessary for the image-based table and reporting summary. Inspected
   the printed discovery equations, Extended Data Figures 3 and 4, Extended Data Table 1, and
   all four reporting-summary pages. No OCR-derived number was used without visual checking.
3. Read the project's research strategy and current language-integration review to distinguish
   the user's representation objective from response prediction.
4. Queried the DOI with “correction Centaur” and the title with an arXiv domain query. The purpose
   was source identity/status and targeted access, not a survey of later criticism. Search results
   included commentary and subsequent models; none was read in full or used as evidence here.
5. Publisher article opens failed and PMC returned browser verification. The supplied full-text
   PDF remained readable. Crossmark was accessible and reported the document current.
6. Located the separate supplementary-information PDF through the institutional repository.
   Download returned HTTP 403. A publisher CDN alternative formed from the DOI and file identifier
   failed DNS resolution. Stopped retrieval; supplementary prompts and detailed baseline
   descriptions are explicitly outside verified coverage.
7. Read the author repository and resolved its tree to commit
   `f8038fb57e052614a1d0aae3e58bf5cca93da883`. Archived two scripts: the Fig. 5 AIC construction
   and the no-history evaluation entry point. These were inspected as text only. Their dataset
   loading or model-inference commands were not run. This is a review-time code snapshot;
   exact correspondence to the publication-time revision was not established.
8. Derived the score-family equivalence and a conflicting-cue example from the printed equation.
   `review_checks.py` checks the derivation using rational arithmetic, and verifies two manually
   transcribed table comparisons. `review-checks.json` preserves the results. These calculations
   do not reproduce the paper's fitted parameters or behavioral experiments.
9. Saved the focused report and evidence comparison in `REVIEW.md`, with source identities,
   access failures and hashes in `sources.json`. No DSL, sample or notebook was modified.
