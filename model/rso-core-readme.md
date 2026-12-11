# RSO Core: Mesarovic's relational systems theory in an ontology

## Purpose and interpretation

The Relational Systems Ontology (RSO) core expresses selected constructs from M. D. Mesarovic's *General Systems Theory and Its Mathematical Foundation* (1967) as explicit, linkable **specifications** in RDF/OWL. Its starting point is a system represented by a mathematical relation, rather than by a list of physical parts. The ontology does not claim that mathematical sets are physical entities, nor that an OWL graph evaluates the mathematical relation. It represents *information about* the relation, its variables, its scope, its construction, and its goals.

The key distinction is between (1) a mathematical system and its possible behaviors, (2) an information artifact specifying that system, and (3) a particular physical occurrence or observation. RSO models the second directly. Optional grounding and trace records connect it to the third without equating them. BFO and CCO provide the upper-level distinction between information content and material entities/processes; they are not replacements for Mesarovic's mathematics.

**Source of truth:** [`model/rso-core.ttl`](model/rso-core.ttl). This guide explains the intended conceptual correspondences; it does not add axioms or executable semantics.

## 1. The conceptual chain: from coordinates to a system

Mesarovic's relational view starts with a collection of variables and their possible values. For an ordered coordinate signature with domains `V1, ..., Vn`, a relation is a subset of their Cartesian product:

`S ⊆ V1 × ... × Vn`.

A tuple `(v1, ..., vn)` belongs to `S` exactly when that combination is permitted by the specified relation. This is more general than a deterministic function: the same input may admit multiple outputs or none.

| Theory concept | RSO core representation | Connection |
| --- | --- | --- |
| System boundary and assumptions | `rso:ModelScopeSpecification`, via `rso:hasScope` | States what the relation is intended to describe and under which conditions. |
| Ordered variables | `rso:ModelSignature` with `rso:hasCoordinate` and `rso:coordinateIndex` | Fixes the coordinates and their ordering. |
| Possible values of each variable | `rso:ValueDomainSpecification`, via `rso:hasValueDomain` | Defines each coordinate's domain, including units or time basis where relevant. |
| Relation `S` | `rso:RelationSpecification`, via `rso:hasRelation` and `rso:relationSignature` | Specifies admissible combinations over a signature. |
| A member of `S` | `rso:TupleSpecification` and `rso:CoordinateBinding` | Encodes a value assignment per coordinate; `rso:hasMemberTuple` asserts positive membership. |
| A scoped system model | `rso:RelationalSystemModel` | Groups scope, signature and relation as one information artifact. |

The links are structural: **model → scope/signature/relation → coordinates → domains**, and **relation → member tuples → coordinate/value bindings**. A signature alone does not define behavior; it supplies the space in which a relation is defined. A tuple alone does not establish a system; it is a candidate or asserted member relative to a relation and signature.

### Terminal systems: inputs and outputs

A terminal system exposes a partition of its boundary coordinates into inputs `X` and outputs `Y`, giving `S ⊆ X × Y`. `rso:TerminalSystemModel` specializes `rso:RelationalSystemModel`; `rso:InputCoordinate` and `rso:OutputCoordinate` identify the two partitions. The notation `(x,y) ∈ S` means that output `y` is compatible with input `x` under the model's scope. It does **not** mean the system must produce exactly one `y`, that `y` has occurred, or that it is acceptable.

## 2. How systems combine: construction, composition and feedback

The relational view supports describing a complex system by relations of constituent systems and rules for combining them. `rso:ConstructiveSpecification` records a method of deriving a relation rather than merely enumerating its tuples. `rso:CompositionSpecification` identifies operand relations using `rso:hasOperandRelation` and describes how shared variables are matched and internal variables projected away. `rso:AuxiliaryStateCoordinate`, referenced by `rso:usesAuxiliaryState`, can represent internal state needed for construction but not exposed at the terminal boundary.

Conceptually, if `S1(x,z)` and `S2(z,y)` share an internal variable `z`, their external composite relation is:

`S(x,y) ⇔ ∃z [S1(x,z) ∧ S2(z,y)]`.

This is an **illustration of relational composition**, not an assertion that every RSO composition uses this exact rule. Shared coordinates must be interpreted compatibly, including domains, units, timing and direction. In the architecture extension, explicit exchange-to-coordinate bindings and an identity assumption or transfer relation make that interpretation visible; a physical connection alone does not prove equality of model variables.

`rso:FeedbackCompositionSpecification` specializes composition for cyclic dependencies. It may reference `rso:DecisionRuleSpecification` through `rso:hasDecisionRule`; the rule specifies a choice under stated information and uncertainty assumptions. Feedback is not merely a drawn loop: its timing, state and solution conditions matter to whether the resulting relation is well-defined. OWL records these specifications but does not solve the feedback equations or check existence and uniqueness of solutions.

## 3. From admissible behavior to goals: G, T and R

A relation answers **what behavior is possible or permitted**. A goal answers **whether a behavior meets a criterion**. These are distinct questions. RSO represents Mesarovic's goal structure with `rso:GoalSpecification` and three connected specifications:

1. **`G` performance mapping** (`rso:PerformanceMapping`, `rso:hasPerformanceMapping`): maps a modeled behavior or tuple to a performance value, such as elapsed reversal time.
2. **`T` reference mapping** (`rso:ReferenceMapping`, `rso:hasReferenceMapping`): maps the relevant context to a reference value or target, such as a context-dependent time limit.
3. **`R` satisfaction relation** (`rso:SatisfactionRelationSpecification`, `rso:hasSatisfactionRelation`): states which pairs of performance and reference values count as satisfactory.

For behavior `s` and context `c`, the conceptual test is **`(G(s), T(c)) ∈ R`**. Thus `G` measures, `T` supplies the comparison reference, and `R` defines the comparison semantics. A threshold is not itself a performance observation, and a performance number is not itself a pass/fail verdict. `rso:hasContextDomain` and `rso:hasPerformanceDomain` identify the relevant domains. `rso:AcceptanceCriterion` is a prescriptive specialization of a goal.

### Worked example: train-door reversal

In the hypothetical example embedded in `model/rso-core.ttl`, the terminal signature contains an input condition and an output elapsed time. A tuple records `enabled_close_with_obstruction` and `1.2` seconds. The illustrative goal specifies `G(tuple) = tuple.elapsed`, `T(enabled_close_with_obstruction) = 1.0 s`, and `R(g,t)` iff `g ≤ t`. Therefore `(1.2 s, 1.0 s) ∉ R`, and the associated **trace-level** assessment is `Fail`. The values are fictional; the example establishes no rail requirement or project finding.

## 4. Model, prediction, observation and assessment are not interchangeable

`rso:PredictiveRelationSpecification`, `rso:ObservedRelationSpecification`, and `rso:PrescribedRelationSpecification` distinguish modeled possibilities, tuples interpreted from observations, and permitted behavior. These are distinct specializations of `rso:RelationSpecification`; the same tuple may appear in more than one without collapsing their meanings.

`rso:TraceRecord` describes a history; `rso:ObservedTrace` and `rso:SimulatedTrace` distinguish the provenance of that history. A trace can be encoded as a tuple with `rso:encodesTraceAsTuple`. `rso:AssessmentRecord` links an acceptance criterion (`rso:usesCriterion`) to a trace (`rso:evaluatesTrace`) or model (`rso:evaluatesModel`) and records an outcome (`rso:hasOutcome`: `Pass`, `Fail`, `InsufficientEvidence`, or `NotApplicable`). An observed tuple may be consistent with a predictive relation and still fail a prescribed goal. Conversely, one passing trace cannot establish that *all* behaviors of a model satisfy the goal.

## 5. Optional grounding in the physical world

`rso:GroundingSpecification` and `rso:CoordinateGrounding` state how a modeled coordinate is interpreted or measured. An `rso:ObservedTrace` may reference a `rso:GroundedBehaviorOccurrence`, a BFO process, using `rso:groundedOccurrence`. This keeps a **record of an occurrence** distinct from the **occurrence itself**, and both distinct from a **relation specification**. Physical grounding is optional: the relational model remains meaningful before an implementation exists. Grounding does not by itself demonstrate that all relevant physical participants, boundaries or conditions have been captured.

## 6. What the ontology does and does not establish

- **OWL/RDF:** declares types, relationships, disjointness and some existential constraints for specifications. It does not compute tuple membership, relational composition, feedback solutions or goal satisfaction.
- **Authored completeness:** coordinate-index uniqueness, complete tuple bindings, domain compatibility and other closed-world checks require validation beyond OWL. An absent triple is not a negative assertion.
- **Evaluation:** an external evaluator would interpret formal expressions, calculate composition, check coverage and evaluate `G`, `T` and `R` against selected tuples or sets of behaviors.
- **Evidence:** a simulation, an observation, a model-wide proof and an acceptance decision are different claims and must not be inferred from one another.

## Suggested reading order

1. `RelationalSystemModel` → `ModelSignature` / `CoordinateDefinition` / `ValueDomainSpecification` → `RelationSpecification` / `TupleSpecification`.
2. `TerminalSystemModel` and input/output partition → `ConstructiveSpecification` / `CompositionSpecification` / `FeedbackCompositionSpecification`.
3. `GoalSpecification` → `PerformanceMapping` (`G`), `ReferenceMapping` (`T`), `SatisfactionRelationSpecification` (`R`).
4. Predictive/observed/prescribed relations → traces → assessments → optional physical grounding.

**Primary theoretical reference:** M. D. Mesarovic, “General systems theory and its mathematical foundation,” 1967, DTIC AD0659485. See [`References.md`](References.md) and the ontology's `dcterms:source` for bibliographic context. The mapping above is an interpretation implemented by RSO, not a claim that Mesarovic used RDF, OWL, BFO or CCO terminology.
