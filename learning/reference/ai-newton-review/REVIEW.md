# AI-Newton (arXiv:2504.01538): a review for DecisionDSL functional-v0.6

You-Le Fang, Dong-Shan Jian, Xiang Li, Yan-Qing Ma. *AI-Newton: A Concept-Driven Physical Law Discovery System without
Prior Physical Knowledge.* arXiv:2504.01538v2 [cs.AI], 11 Dec 2025. Peking University. Code:
<https://github.com/Science-Discovery/AI-Newton>. PDF: [2504.01538.pdf](2504.01538.pdf), the 6-page Letter only.
The supplementary materials, which hold the DSL, the recommendation engine and the computational engine, are cited
as [39] and are **not** in this folder.

Read 2026-10-02 at Norman's request, while building functional-v0.6
([design](../../../design/functional-v0.6/DESIGN.md)). The design follows Norman's own architecture; this paper is
the system his analogy table draws on.

## 1. What the system does, in its own numbers

- **Input:** 46 predefined classical-mechanics experiments, all simulated with Gaussian measurement noise. They
  involve balls (small, or celestial), springs and inclined planes, from free motion up to chained 4-ball, 4-spring
  systems.
- **Output, on average across test cases:** about **90 physical concepts** and **50 general laws**, among them energy
  conservation, Newton's second law and universal gravitation. That took about 48 hours, with at most 1,200 trials,
  on 128 CPU threads and one A40 GPU.
- **No prior physics:** the only starting concepts are space-time coordinates. Mass, energy and force are discovered.
- **Order of discovery (Fig. 3):** simple concepts come early and complex ones late. Mass `m`, velocity `v` and the
  spring constant `k` arrive within about 100 trials; force-related concepts after about 700.
- **An equivalence it finds by itself:** mass defined two ways is numerically equal. Gravitational mass comes from a
  spring stretched under gravity, inertial mass from a horizontal spring-mass oscillation. That is the weak
  equivalence principle.

## 2. How it works

**Two bases.**
- The **experiment base** stores each experiment's objects, geometry, parameters, space-time coordinates and a data
  generator.
- The **theory base** stores **symbols**, **concepts** and **laws**, in an explicit physical DSL.

**Three kinds of concept.**
- *Dynamical* concepts are expressions over earlier ones: velocity is `C1 := ∀i: Ball, dx[i]/dt`.
- *Intrinsic* concepts, such as mass, are defined by their **measurement procedure**. The mass of ball *i* is "hang
  it on spring *s* in experiment ExpName and read the elongation" (`C2`), so its value can be recovered by running
  that experiment, which keeps the concept the same across problems.
- *Universal constants* are independent of all objects.

**Two kinds of law.**
- *Specific* laws hold for one experiment, in specific forms.
- *General* laws hold across experiments, in general forms, and are instantiated as specific dynamical equations. Eq.
  (4) is derived from the general law (3).

**The workflow, run as repeated trials.**
1. **Selection:** a recommendation engine chooses one experiment and a few concepts for each trial. It uses a
   UCB-style value with an adaptive neural network, balancing exploration and exploitation.
2. **Era control:** each trial has a wall-clock limit. If no new knowledge appears for enough trials, the limit grows
   exponentially and a new era begins. This keeps early work on simple experiments.
3. **Search for laws:**
   - specific laws by symbolic regression (direct instantiation and verification, plus PCA-based differential
     polynomial regression);
   - general laws by **plausible reasoning** (Pólya): if a general law holds in many experiments but fails in this
     one, try to restore it by adding simple terms. For example, kinetic-energy conservation fails for springs; adding
     an elastic potential term restores it.
4. **Simplification and classification:**
   - the Rosenfeld-Gröbner algorithm reduces laws to minimal forms;
   - controlled-variable analysis finds which objects and parameters a law depends on.
5. **Extraction:**
   - a quantity conserved in one experiment suggests a new concept;
   - specific laws that also hold in several other experiments are proposed as general laws.

   Everything is added to the theory base.

**Their stated reason for not using an LLM:** they rediscover known physics, which an LLM already knows. They expect
LLMs could later replace or augment the DSL, the recommendation engine and the plausible-reasoning parts.

## 3. What transfers to DecisionDSL

| AI-Newton | DecisionDSL v0.6 | consequence for the build |
|---|---|---|
| specific law (one experiment) | the program found for one decision | keep both levels explicitly: a case program, and the library rules it instantiates |
| general law, proposed when a specific law holds in other experiments | a library rule, proposed when the same case-level pattern reconstructs several decisions | a rule candidate needs reuse across cases before acceptance, as in our checklist C16 and the scoring in DESIGN §4 |
| **plausible reasoning: extend a general law that fails here by adding terms** | **stage 3, rule extension.** The paper adds terms rather than dropping them, so the analogue is adding a premise or alternative, not only relaxing one | extension tries both relaxing a condition and adding an alternative condition from the case's observations |
| a conserved quantity becomes a concept | a sub-pattern that recurs across case programs becomes a concept: compression | concept discovery has two sources: repairing a failure (§12 of Norman's paste) and compressing recurring patterns |
| intrinsic concept defined by its measurement procedure | a stable property of a person, defined by **how it is observed**, such as "keeps what they earn", measured by a refusal that gives that reason | when a concept is about the person, record the observation procedure that defines it, so the same concept is recovered the same way in each case |
| equivalence of two independently defined concepts (inertial vs gravitational mass) | two concepts discovered by different routes that hold in exactly the same cases | the redundancy check merges them, and reports the equivalence as a finding |
| Gröbner simplification, controlled-variable classification | logical simplification and subsumption checks (MECE checklist B7–B10) | run the checker on each accepted candidate |
| recommendation engine and era control | which failed decision to work on next, and how large a concept to enumerate | start with the simplest failures and the smallest concepts, and raise the size bound only when nothing is found |

## 4. Where DecisionDSL is not like AI-Newton

1. **No data generator, so no controlled variables.** AI-Newton can re-run any experiment with new parameters.
   A decision happens once, and we cannot vary its conditions. Controlled-variable analysis has no direct analogue.
   The nearest substitute is comparing cases that differ in one observation.
2. **Tiny, symbolic, sparse data.** AI-Newton fits numeric time series with known noise. We have 20 conversations,
   each with a few dozen observations in words, and the "noise" is people being inaccurate, redundant and
   contradictory. Norman's point is that ranking the strongest chains is part of the search.
3. **The conclusion is a choice, not a trajectory.** A physical law must predict every data point. A decision program
   must reach one observed choice, and many programs can (the paste's §17: outcome correctness is not process
   plausibility). AI-Newton's laws are pinned down by the data; our rules are underdetermined by it.
4. **Ground truth.** AI-Newton is judged by rediscovering known laws. There is no agreed list of human reasoning rules
   to rediscover, so acceptance has to rest on reuse, transfer to held-out cases and compression, never on one case.
5. **Scale.** About 90 concepts and 50 laws took 48 hours on 128 threads, over 46 experiments with unlimited data.
   Our enumeration must be heavily bounded: small concepts, and only over observations of failed cases.
6. **LLM boundary.** AI-Newton excludes LLMs so as not to import known physics. We keep the LLM only for extraction,
   for a different reason: so that invented explanations do not mix with observations. The paper's own outlook
   (LLMs proposing candidates later) matches the "both" option Norman declined for now.

## 5. What the v0.6 build takes from it

The v0.6 design is Norman's pasted architecture. This paper is a supporting reference, recorded in
[design/functional-v0.6/DESIGN.md](../../../design/functional-v0.6/DESIGN.md) §12:
- two levels, case program and library rule;
- rule extension both relaxes a condition and adds one;
- concepts come from repairs and from compression;
- concepts about a person record the observations that define them;
- equivalent concepts are merged, and the merge is reported;
- discovery goes simplest first, with the size bound raised only when nothing is found.
