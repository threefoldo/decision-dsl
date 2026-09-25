# Reasoning with Concepts — chapter guide

Peter Gärdenfors and Matías Osta-Vélez, *Reasoning with Concepts: Conceptual Spaces as a Framework*. MIT Press, 2026. DOI: [10.7551/mitpress/15931.001.0001](https://doi.org/10.7551/mitpress/15931.001.0001). Publication date: May 26, 2026. Paperback ISBN 9780262053402; PDF ISBN 9780262053419. [Publisher record](https://mitpress.mit.edu/9780262053402/reasoning-with-concepts/).

Prepared September 22, 2026. All eleven main-text chapters are available locally. These notes draw on their substantive sections and conclusions; they are not a proof-by-proof audit or an independent review of every cited experiment. Separate front matter, bibliography, and index are not in the local archive. Source identities, hashes, and page mappings are in [SOURCES.json](SOURCES.json). The earlier [critical review](REVIEW.md) remains a separate document.

The central proposal is that what a concept means partly determines what one can infer with it. A representation should expose the dimensions, relations, and geometry that make these inferences possible. The book develops this proposal for several kinds of reasoning, rather than reducing them all to a single rule system.

“Project implication” and the examples marked “our example” below are interpretations for Decision DSL, not specifications supplied by the authors. The short checks are reading aids with suggested answers.

## Chapter navigation

- [1. Introduction](#chapter-01)
- [2. Conceptual Spaces as a Framework](#chapter-02)
- [3. Lexical Entailment in Conceptual Spaces](#chapter-03)
- [4. Induction as Knowledge-What](#chapter-04)
- [5. Reasoning Based on Expectations](#chapter-05)
- [6. Generics](#chapter-06)
- [7. Category-Based Induction](#chapter-07)
- [8. Analogies](#chapter-08)
- [9. Coherence](#chapter-09)
- [10. Essences](#chapter-10)
- [11. Conclusion](#chapter-11)

<a id="chapter-01"></a>

## 1. Introduction

**Source:** pp. 1–12, especially §§1.1–1.6. [Local chapter](c000400_9780262053419.pdf).

Reasoning connects available information to a conclusion under standards of relevance and justification. Conservative inference preserves information already contained in the premises; ampliative inference goes beyond it and can therefore be wrong. The authors challenge the idea that the important structure of reasoning can always be captured independently of the content of concepts.

They compare logical and Bayesian approaches, then propose a framework that explicitly represents conceptual content. Four quantities organize the book: similarity compares items, typicality locates an item relative to a category prototype, diagnosticity concerns how distinguishing a feature is, and coherence concerns how a category's properties fit together. These quantities answer different questions. A feature may be characteristic of a category without distinguishing it from neighboring categories.

The book's ambition is a common representational basis for lexical entailment, induction, expectations, generics, and analogy. It proposes models and testable predictions; it does not supply a complete implemented reasoning system.

**Project implication:** Record what kind of inference an operation performs and what conceptual information it uses. An attractive similarity score alone cannot justify every conclusion.

**Check:** Does resemblance between two animals entail that they share an unseen biological property? **Suggested answer:** No. It can support an ampliative inference; it does not provide deductive certainty.

<a id="chapter-02"></a>

## 2. Conceptual Spaces as a Framework

**Source:** pp. 13–36, especially §§2.1–2.7 and 2.9. [Local chapter](<Conceptual Spaces as a Framework.pdf>).

Conceptual spaces occupy an intermediate level between symbolic descriptions and neural or other subsymbolic representations. Their coordinates are meaningful quality dimensions, such as hue, brightness, size, or temperature. A domain groups dimensions that belong together. Integral dimensions cannot be assessed independently in the relevant perceptual representation; separable domains can contribute differently to a task.

The space has geometric or topological structure. A natural property is represented by a convex region within a domain: intermediate cases remain in the region. An object concept combines regions across domains and correlations between them. Thus a concept is richer than a list of independently permitted feature values. The authors distinguish concepts as mental representations from categories as their extensions, and distinguish natural kinds from arbitrary classes.

Prototypes support graded typicality. Distance supports similarity, often through exponential decay, while salience weights explain why a task changes which dimensions matter. Diagnosticity additionally needs a comparison context. Neither every dimension nor every property must have an informative prototype. The chapter also considers neural evidence, existing implementations, and the difficulties of obtaining psychologically meaningful spaces from learned representations.

**Project implication:** A domain needs more than named fields. Its valid comparisons, distances, ordering or betweenness, and cross-domain relations determine which operations have meaning. Requiring explicit operation contracts is our engineering interpretation of this structure, not a DSL syntax found in the book.

**Check:** Can a hue angle be compared using the same distance as a length? **Suggested answer:** Not automatically. Hue wraps around; an ordinary linear distance would treat nearby colors across the endpoint as far apart. This is our illustrative example.

<a id="chapter-03"></a>

## 3. Lexical Entailment in Conceptual Spaces

**Source:** pp. 37–50, §§3.1–3.3. [Local chapter](c002200_9780262053419.pdf).

Some inferences follow from understanding a word. Knowing a taxonomic relation or a spatial relation can license a conclusion without learning a new empirical regularity. The chapter contrasts accounts based on meaning postulates with explanations based on operations over conceptual representations.

The mechanism depends on the representation. Taxonomic inference can exploit containment relations; relational words can change which element is being profiled within a shared conceptual structure. Spatial prepositions require spatial geometry, including representations relative to a landmark. The authors use these examples to argue for domain-specific algorithms rather than treating semantic competence as a stock of unrelated implication rules.

These lexical inferences are intended to be necessary, given the meanings and relevant context. They differ from a typical property inferred about a category member. The chapter explicitly leaves a systematic treatment of all common lexical types unfinished.

**Project implication:** Distinguish a definitional or lexical consequence from a defeasible expectation. Support operations appropriate to the relation being represented. Merely storing `is-a`, for example, does not supply a general solution to spatial or relational reasoning.

**Check:** Are “a robin is a bird” and “a bird flies” the same kind of claim? **Suggested answer:** No. The first can express taxonomic containment; the second normally expresses an expectation with exceptions. This comparison is our example.

<a id="chapter-04"></a>

## 4. Induction as Knowledge-What

**Source:** pp. 51–62, especially §§4.2–4.6. [Local chapter](c002600_9780262053419.pdf).

The chapter reframes induction as learning what kinds of things are like. It distinguishes knowledge-that, knowledge-how, and knowledge-what. Propositional facts and practical skills do not exhaust knowing what an object or substance is: this also includes an organized grasp of its characteristic properties and their relations.

A concept supports induction when its properties form a meaningful structure rather than an arbitrary linguistic grouping. In conceptual spaces, natural properties and categories are constrained by the geometry of domains. Generalizing can mean extending observations to similar and intermediate cases, not only constructing a universally quantified sentence. Learning a relation between a substance and a taste or biological effect enriches knowledge-what.

The authors connect these distinctions to different forms of memory and argue that many philosophical puzzles about induction arise from an exclusive focus on propositions. This is their philosophical proposal, not a proof that empirical validation is unnecessary. They explicitly retain the need for repeated observations, variation, precision, and generalizability.

**Project implication:** Represent learned relations between properties and concepts, including the observations and scope that support them. Do not turn a limited sample into an exceptionless definition.

**Check:** What changes when observations reveal a relation between ripeness and sweetness? **Suggested answer:** The concept gains a predictive relation between domains, not merely another disconnected field value. This is our example.

<a id="chapter-05"></a>

## 5. Reasoning Based on Expectations

**Source:** pp. 63–84, especially §§5.2–5.5 and 5.9. [Local chapter](c003300_9780262053419.pdf).

An expectation fills in what has not been stated using background conceptual knowledge. The chapter derives an ordering of expectations from typicality: some properties are more central to a concept and harder to give up than others. Expectations are graded and depend on the agent's background and context.

New, more specific information can change that ordering. Learning an exception should revise affected expectations rather than produce a contradiction that invalidates the entire representation. This gives conceptual content to nonmonotonic reasoning, where adding information can withdraw a previous conclusion. Correlations between dimensions help explain why updating one part of a representation changes others.

The chapter also discusses reasoning tasks conventionally called fallacies and the role of expectation violation in the word “but.” These analyses depend on what the task is taken to ask; they do not make a typicality ranking identical to a probability distribution. The authors limit their developed account to object concepts and acknowledge that implementations and extensions to events and other relational concepts remain to be built.

**Project implication:** An inferred default needs a basis, context, strength, and revision path. Explicit observations and default completions should remain distinguishable.

**Check:** If a default conclusion is withdrawn after new information, was the system necessarily inconsistent? **Suggested answer:** No. Withdrawal is expected behavior for a defeasible inference. It would be a problem if the claim had been represented as necessary.

<a id="chapter-06"></a>

## 6. Generics

**Source:** pp. 85–102, especially §§6.1–6.5 and 6.7. [Local chapter](c004300_9780262053419.pdf).

Generic sentences describe kinds without an explicit numerical quantifier. The authors show why their acceptance cannot be explained by a single prevalence threshold. A generic can be informative even when its predicate applies to relatively few members; conversely, a common feature may communicate little about the kind.

They distinguish property generics, grounded in characteristic or typical properties, from diagnostic generics, grounded in features that distinguish a category from an appropriate contrast class. Their account treats generics as defeasible expectations supported by background knowledge. Evaluating one requires knowing the relevant concept, comparison categories, and communicative setting.

The chapter also discusses how hearing generics can change conceptual knowledge and how generics participate in learning and teaching. Some proposed developmental connections are explicitly speculative. Normative generics, which prescribe how members of a group should behave, lie outside the developed account of descriptive generics.

**Project implication:** Keep generic, universal, statistical, and normative claims separate. A diagnostic claim must specify its contrast class; a generic should not silently become a probability or an obligation.

**Check:** Does an accepted generic imply that every member has the property? **Suggested answer:** No. A universal assertion and a generic have different commitments; the distinction must survive translation into the DSL.

<a id="chapter-07"></a>

## 7. Category-Based Induction

**Source:** pp. 103–132, especially §§7.2–7.5. [Local chapter](c005100_9780262053419.pdf).

Category-based induction projects a property from one or more premise categories to a conclusion category. Its strength depends on background conceptual organization, not just the number of observed instances. The authors model contributions from similarity, typicality, and the relationship between premise and conclusion regions.

Multiple premises matter through their arrangement and coverage. Geometric betweenness and convex combinations can make a conclusion well supported by premises that jointly span the relevant region. Premise diversity is therefore not a rule that every additional, more distant example must strengthen every inference. The projected property and the relevant domain matter.

The chapter compares the proposed account with similarity-coverage, feature-based, and other approaches. It reports experiments involving conceptual proximity and related evidence concerning the timing of diversity and typicality effects. These studies support particular predictions; they are not an end-to-end validation of every proposed formula or of a general AI implementation.

**Project implication:** An induction operation should identify premise categories, the projected property, the conclusion category, geometry, and aggregation rule. A collection of category labels is insufficient to compute inferential strength.

**Check:** Why can two examples convey more than two repetitions of one example? **Suggested answer:** Their positions may cover a broader relevant region. Whether that improves the inference depends on the target and the property being projected.

**Reviewer's caution:** The existing [critical review](REVIEW.md) identifies a problem with the derivation from equations 7.1 to 7.2 on p. 110. Preserve the representational insight without treating that derivation as verified.

<a id="chapter-08"></a>

## 8. Analogies

**Source:** pp. 133–154, especially §§8.2 and 8.4–8.9. [Local chapter](c005800_9780262053419.pdf).

The chapter focuses on proportional analogies: given a relation between A and B, find something related to C in a corresponding way. Solving this is a structured search problem. One first identifies the relevant relation and dimensions, restricts the search, and then evaluates possible completions.

Four families need different representations. Concept analogies can compare transformations within a common space. Property analogies link object concepts to regions in a property domain. Event analogies compare actions, force patterns, or results. Part-whole analogies depend on the structural organization of objects. A vector offset can help in the first family, but subtracting a fruit concept from a color property is not automatically meaningful.

Salience explains why a particular relation makes an analogy apt. Shared structure is selective: the useful correspondence does not assert that all properties transfer. The proposed search procedures are candidates for implementation, with some related proof-of-concept work discussed.

**Project implication:** Represent the relation preserved by an analogy and its input/output types. Different analogy operators may share a search interface while requiring distinct semantic structures.

**Check:** Why should an object-to-color analogy and a hand-to-arm analogy use different operations? **Suggested answer:** One traverses a property relation; the other traverses a part-whole structure. Their validity conditions differ even if the surface sentence pattern is identical.

<a id="chapter-09"></a>

## 9. Coherence

**Source:** pp. 155–176, especially §§9.1–9.3 and 9.5. [Local chapter](c006800_9780262053419.pdf).

Coherence concerns why a set of properties belongs together as a concept. The chapter compares explanations based on shared features and intuitive causal theories, then proposes that structured covariation helps explain both. Features that vary together let an agent predict some properties from others.

Principal component analysis provides the proposed mathematical tool. If a small number of components captures much of the variation among exemplars, the concept has a compressible structure. The authors connect this to learnability, inductive potential, and judgments about natural and social categories. The direction of variation can be meaningful: an example involving strawberries interprets coordinated variation in properties in terms of ripeness.

This account explains perceived conceptual organization; it does not establish that a statistical component is a physical cause. The chapter discusses causal knowledge separately and notes that mixed continuous and discrete data may require methods other than ordinary PCA.

**Project implication:** Preserve cross-property dependencies, the exemplar population, measurement scales, and the method used to estimate coherence. An unexplained number called “coherence” is not reusable evidence.

**Check:** Do highly correlated features prove a common causal mechanism? **Suggested answer:** No. They establish statistical structure under the measurement and sampling assumptions; causal interpretation requires additional support.

**Reviewer's caution:** [REVIEW.md](REVIEW.md) and [REVIEW-CHECKS.py](REVIEW-CHECKS.py) distinguish the proposed measure from stronger claims about broader categories and highlight a centering ambiguity. Do not silently treat those claims as established mathematical consequences.

<a id="chapter-10"></a>

## 10. Essences

**Source:** pp. 177–192, especially §§10.2–10.7. [Local chapter](c007400_9780262053419.pdf).

The authors address psychological essentialism: people often assume that members of a kind share a hidden nature that explains their visible properties and preserves identity through surface changes. Their aim is to explain this pattern of thought, not to prove that every category has a mind-independent essence.

They extend the covariance account from the previous chapter. Dominant components can organize many observable properties around a small number of underlying directions. These directions provide a candidate representation for what an agent treats as an essence or an essence placeholder. Richer structure supports more predictions about a category member.

The chapter connects this proposal to categorization, induction, causal expectations, labels, and generics. Learning a noun can encourage an assumption that the named objects share stable, informative structure. Because the account is cognitive, a person's attribution of essence can change with learning; it need not track an immutable definition.

**Project implication:** Keep perceived essence, learned latent structure, defining criteria, and established causal mechanisms distinct. A useful statistical summary should not automatically become an identity condition or a necessary property.

**Check:** If a learned principal component changes when new observations arrive, must the underlying objects have changed their nature? **Suggested answer:** No. The representation or evidence may have changed. The chapter's account concerns how agents organize knowledge.

<a id="chapter-11"></a>

## 11. Conclusion

**Source:** pp. 193–198, §§11.1–11.2. [Local chapter](c008200_9780262053419.pdf).

The conclusion returns to the main claim: reasoning and conceptual representation should be studied together. The preceding models use common resources—domains, regions, prototypes, distances, and correlations—to address phenomena often studied separately. This unification is the main theoretical contribution.

The authors situate their proposal alongside Bayesian models and connectionist approaches. They argue for explanatory advantages of conceptual spaces and point to possible connections with neural representations, while leaving the comparison open to further empirical tests. Their discussion of rapid human concept learning and learned machine representations describes research challenges, not a demonstrated universal advantage of one implemented system.

For a project, the book is therefore a source of representational hypotheses and operation designs. It is not an implementation specification and does not validate an arbitrary distance metric, prototype extraction method, or inference threshold.

**Project implication:** Evaluate the representation, the reasoning algorithm, and the quality of the resulting decision separately. A language that can express the book's structures still needs meaningful domain models and independent evidence that its operations behave as intended.

**Check:** What evidence would show that a faithful implementation is useful? **Suggested answer:** Correct execution of specified operations, preservation of source meanings, and successful predictions or decisions on appropriate independent cases. These are distinct evaluation questions.

## Reading priorities and unresolved points

For concept and operation design, start with chapters 2, 3, 5, and 8. Read chapters 4, 6, and 7 before designing learning, generic claims, or property projection. Read chapters 9–10 before introducing coherence scores or latent “essence” fields.

The book supports treating geometry and relations as meaningful parts of representation. It does not by itself specify every operation for every possible domain. In particular, a cyclic domain, an ordered scale, a probability space, and a part-whole structure should not be assumed to support identical operators. That is a project design conclusion to test, not a quotation from the authors.

The earlier review's concerns about diagnosticity (chapter 2, p. 30; chapter 6, p. 95), the induction-score derivation (chapter 7, p. 110), and coherence (chapter 9, pp. 166–168) remain relevant. This chapter guide does not supersede those concerns or claim that they have been resolved.
