# Search under uncertainty: three ideal examples (Foundation v2.4)

These notebooks show what [Foundation v2.4](../../../../FOUNDATION-v2.4.md) asks the DSL to do. The program
searches the problem space for a combination of facts and rules that already exists there, satisfies every
constraint, and reaches the person's choice. A vague word gets its meaning from that combination.

| Notebook | What the person said, and what they chose | What it shows |
|---|---|---|
| [01 A cheap car](01_cheap_car.ipynb) | "I need a cheap car to get to work. We have two kids." Bought the used compact. | "Cheap" read against her group's typical price; rules found from her facts; "no path" for the SUV and for the minivan, each with its reason |
| [02 A safe phone](02_safe_phone.ipynb) | "I like iPhone because it's safe, but I don't want to spend too much." Bought the iPhone. | A stated reason against a soft limit: the search tries both weighing rules; a later fact shortens the path |
| [03 Leaving a job](03_leave_job.ipynb) | "I might leave my job. Growth matters, but I can't afford a large pay cut." Took offer X. | "Large" is 15%, 10% or 5% depending on whose information it is read against; a hard limit is never weighed away |

Each notebook has three pictures:
- the **problem space**, with the path drawn in blue;
- a **step grid** showing which meaning or rule removed or ranked each option;
- the **search in order**, one row per attempt, from the person's information to the population's.

Each also shows the rules the search found, a table of every attempt, the quality of each path, and editable
what-if cells: a new fact, or a different choice.

**How the cells are split.** A DSL cell starts with `%%dsl NAME` and contains only the DSL program: a
`(problem ...)`, or a `(variant BASE ...)` that adds a fact, removes one, or changes the choice. It runs in Racket
(`run-search.rkt`, using the search in `search-sketch.rkt`), and the result is stored in the Python variable `NAME`.
All other code cells are Python (`search_view.py`), and only display that result: tables, pictures, quality scores.
No cell mixes the two.

**Status.** The notation is a proposal and `search-sketch.rkt` a small reference engine written for these
illustrations. Neither is DSL v0.2, which cannot search (Foundation v2.4, §7). The rule library
(`library-everyday-v0.dsl`) holds everyday rules written for these examples; they are not yet extracted from the
three books. All prices and percentages are illustrative, not data.

**Run.** Use the SolveIt (GPT-5.6) kernel and Restart & Run All; Racket 9.2 and matplotlib are needed. Empty
`%prompt` cells make no model call. `python make_notebooks.py` rebuilds the notebooks.
