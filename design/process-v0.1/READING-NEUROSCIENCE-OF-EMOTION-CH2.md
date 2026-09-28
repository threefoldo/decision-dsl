# Reading note: Adolphs & Anderson, *The Neuroscience of Emotion* (2018), chapter 2, "A Framework for Studying Emotions"

2026-09-27 · book pp. 29–57 (PDF pp. 45–73), figures 2.1–2.5 read. Page numbers below are the book's. Companion to
[DISCUSSION.md](DISCUSSION.md).

## Their worked case: the mouse and the looming shadow (pp. 52–56, fig. 2.5; Yilmaz & Meister 2013)

A mouse explores a box that has a nest in one corner. At time 0 a dark circle expands on a monitor overhead, like a
diving hawk:
- **far from the nest** (about 230 pixels away): the mouse **freezes**;
- **near the nest:** it **runs into the nest** within about half a second;
- **a larger shadow:** more defensive behaviour.

The experimenters control a few inputs: the shadow's size, whether there is a nest, and its distance. They record
the behaviour. The inferred computation uses **threat imminence** (how close the danger is) and **escape potential**
(whether there is somewhere to flee). The choice between freezing and fleeing depends on both.

An emotion is modelled as a function from inputs in context to outputs. The model is tested by varying the inputs.

## How they model an emotion

1. **Defined by what it does, not by what it is made of** (pp. 39–43, fig. 2.3). A clock is "a device that measures
   time", whatever its mechanism. An emotion is a central state defined by its causal relations:
   - **fan-in:** many stimuli cause the same state;
   - **fan-out:** one state coordinates many outputs: observed behaviour, subjective report, psychophysiology,
     cognitive changes, somatic responses;
   - **context and volitional control** modulate it;
   - **every output is only partial evidence** for the state, including the verbal report;
   - **its relations to other mental states** (memory, attention, belief) belong in the definition. That list ends in
     "and so forth", "a large promissory note" (p. 41).
2. **Four levels of functional description** (pp. 42–43):
   - evolutionary: what the emotion is for;
   - organism: stimulus → state → behaviour;
   - circuit: what a region computes;
   - single neuron: elementary pieces.

   The evolutionary level anchors "what the emotion is really about".
3. **Instance and kind** (pp. 43–45). Each instance is a brain state (token identity). Whether a kind such as "fear"
   maps to a kind of brain state (type identity) is empirical. They expect several mechanisms that share a set of
   computations. Physical form alone does not group instances (an hourglass, a chip, a sundial), so behaviour, ideally
   in the natural environment, is indispensable.
4. **Proper function and malfunction** (pp. 43–49, box 2.2). The mouse freezing at a monitor circle is an error: the
   circuit evolved for real shadows. PTSD is fear with a detection threshold set for a battlefield, operating at
   home. It is set low because a false alarm costs little and a miss is fatal (a signal-detection view). Errors
   expose the mechanism.
5. **Feelings set aside** (pp. 49–51). A science of emotion "should not be based on self-reports of feelings in
   people". The analogy is vision science, which studies seeing through behaviour. Blindsight patients avoid
   obstacles while reporting that they see nothing.
6. **A functional architecture with no anatomy** (pp. 54–55, fig. 2.4, Mobbs et al. 2015):
   - **input:** imminence, running from safety through pre-encounter and post-encounter threat to an attack in
     progress;
   - **strategies,** switching as imminence rises: prediction and passive avoidance → orienting (attention,
     freezing) → assessment (tracking, safety search) → defense (fight, flight or freeze);
   - **thresholds** trigger the switches ("stimulus appears", "danger threshold breached");
   - **appraisal and cognitive control** modulate every stage.

   "It could be a blueprint for building a robot." They relate it to appraisal theory (Lazarus, Scherer): a sequence
   of decisions about a stimulus's relevance to the person's goals and abilities. They criticise appraisal theory
   because it covers humans only, and because its criteria were "derived primarily from the intuition of the
   researchers rather than objective data".
7. **How to make progress** (pp. 30–39):
   - **correlation is not mechanism:** a speedometer predicts speed, and amygdala activity is a marker;
   - **intervention without a model is not understanding:** finding the light switch by trial, or treating
     depression with Prozac without knowing why it works;
   - **so zoom in and zoom out:** zoom in on one small, controlled question; zoom out to a functional or
     computational interpretation;
   - **open questions:** how the level of fear is encoded, and how a fear state changes decisions. No emotion state
     causes behaviour alone; it acts together with memory, attention and perception.

## What carries over to DecisionDSL, and what does not

- **Fig. 2.4 is essentially a decision program:** inputs, thresholds and a choice among strategies, with no claim
  about anatomy. A DSL program is the same kind of object.
- **The mouse experiment is a discriminating probe:** vary one input (distance to the nest), hold the rest, and see
  which account predicts the switch from freezing to fleeing. They can do this because they control the
  environment; fixed survey data usually cannot.
- **Instance and kind map onto per-person programs.** A program fitted to one person is an instance. Whether one
  process explains many people is the question tested across people.
- **Self-report is one output among many,** which is consistent with process test 01, where firm promises were kept
  at the base rate.
- **The critique of appraisal theory applies to us.** Rules written by a researcher or an LLM, labelled
  illustrative, remain intuitions until data constrain them.
- **Malfunctions as evidence:** a decision rule applied outside the context it fits could be looked for in misses.
- **What does not carry over:** several independent outputs per episode, and control over the stimulus. A survey
  answer or a donation gives one output, and the stimulus is whatever the study recorded.
