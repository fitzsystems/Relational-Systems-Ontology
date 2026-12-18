# RSO Core: Mesarovic's relational systems theory in an ontology

## Purpose and interpretation

The Relational Systems Ontology (RSO) core expresses selected constructs from M. D. Mesarovic's *General Systems Theory and Its Mathematical Foundation* (1967) as explicit, linkable **specifications** in RDF/OWL. Its starting point is a system represented by a mathematical relation, rather than by a list of physical parts. The ontology does not claim that mathematical sets are physical entities, nor that an OWL graph evaluates the mathematical relation. It represents *information about* the relation, its variables, its scope, its construction, and its goals.

The key distinction is between (1) a mathematical system and its possible behaviors, (2) an information artifact specifying that system, and (3) a particular physical occurrence or observation. RSO models the second directly. Optional grounding and trace records connect it to the third without equating them. BFO and CCO provide the upper-level distinction between information content and material entities/processes; they are not replacements for Mesarovic's mathematics.

**Source of truth:** [`model/rso-core.ttl`](model/rso-core.ttl). This guide explains the intended conceptual correspondences; it does not add axioms or executable semantics.

## 1. The conceptual chain: from coordinates to a system

Mesarovic's relational view starts with a collection of variables and their possible values. For an ordered coordinate signature with domains `V1, ..., Vn`, a relation is a subset of their Cartesian product:

`S ⊆ V1 × ... × Vn`.

A tuple `(v1, ..., vn)` belongs to `S` exactly when that combination is permitted by the specified relation. This is more general than a deterministic function: the same input may admit multiple outputs or none.

> ### Thermostat Example ###
>
> Let me illustrate the above idea with a simple example:
> * Take domains of interest as being the ambient room temperature `a` and the heating of air in the room, `h`. These domains are equivalent to `V1` and `V2` mentioned above.
> * `a` can take `{cold, hot}`, and `h` can take `{heating, idle}`.
> * The Ordered Coordinate Signature here is `(a,h)`.
> * The Cartesian Product of the Ordered Coordinate Signature is therefore the set of the following tuples, `{(cold, heating), (cold, idle), (hot, heating), (hot, idle)}`.
> * A working relationship, however, only takes a subset of this Cartesian Product, i.e. `{(cold, heating), (hot, idle)}`.
> * Hence `S = {(cold, heating), (hot, idle)}`

| Theory concept | RSO core representation | Connection |
| --- | --- | --- |
| System boundary and assumptions | `rso:ModelScopeSpecification`, via `rso:hasScope` | States what the relation is intended to describe and under which conditions. |
| Ordered variables | `rso:ModelSignature` with `rso:hasSlot`; each `rso:CoordinateSlot` names its coordinate with `rso:slotCoordinate` and its position with `rso:coordinateIndex` | Fixes the coordinates and their ordering. Position belongs to the slot, so one coordinate definition can sit at different indices in different signatures. |
| Possible values of each variable | `rso:ValueDomainSpecification`, via `rso:hasValueDomain` | Defines each coordinate's domain, including units or time basis where relevant. |
| Relation `S` | `rso:RelationSpecification`, via `rso:hasRelation` and `rso:relationSignature` | Specifies admissible combinations over a signature. |
| A member of `S` | `rso:TupleSpecification` and `rso:CoordinateBinding` | Encodes a value assignment per coordinate; `rso:hasMemberTuple` asserts positive membership. |
| A scoped system model | `rso:RelationalSystemModel` | Groups scope, signature and relation as one information artifact. |

The links are structural: **model → scope/signature/relation → slots → coordinates → domains**, and **relation → member tuples → coordinate/value bindings**. A signature alone does not define behavior; it supplies the space in which a relation is defined. A tuple alone does not establish a system; it is a candidate or asserted member relative to a relation and signature.

### Terminal systems: inputs and outputs

A terminal system exposes a partition of its boundary coordinates into inputs `X` and outputs `Y`, giving `S ⊆ X × Y`. `rso:TerminalSystemModel` specializes `rso:RelationalSystemModel`. Each slot of a terminal signature has a `rso:terminalRole`, either `rso:InputRole` or `rso:OutputRole`, and every terminal signature has at least one of each. Input and output are roles within one signature, not types of the coordinate: in a series composition, the coupling coordinate is an output slot of the first operand and an input slot of the second, and both slots reuse the same coordinate definition. The notation `(x,y) ∈ S` means that output `y` is compatible with input `x` under the model's scope. It does **not** mean the system must produce exactly one `y`, that `y` has occurred, or that it is acceptable.

## 2. How systems combine: construction, composition and feedback

The relational view supports describing a complex system by relations of constituent systems and rules for combining them. `rso:ConstructiveSpecification` records a method of deriving a relation rather than merely enumerating its tuples. `rso:CompositionSpecification` identifies operand relations using `rso:hasOperandRelation` and describes how shared variables are matched and internal variables projected away. `rso:AuxiliaryStateCoordinate`, referenced by `rso:usesAuxiliaryState`, can represent internal state needed for construction but not exposed at the terminal boundary of the constructed model. It may still appear in an operand's signature, including at that operand's boundary.

Conceptually, if `S1(x,z)` and `S2(z,y)` share an internal variable `z`, their external composite relation is:

`S(x,y) ⇔ ∃z [S1(x,z) ∧ S2(z,y)]`.

This is an **illustration of relational composition**, not an assertion that every RSO composition uses this exact rule. Shared coordinates must be interpreted compatibly, including domains, units, timing and direction. In the architecture extension, explicit exchange-to-coordinate bindings and an identity assumption or transfer relation make that interpretation visible; a physical connection alone does not prove equality of model variables.

`rso:FeedbackCompositionSpecification` specializes composition for cyclic dependencies. Any constructive specification, open-loop or feedback, may reference a `rso:DecisionRuleSpecification` through `rso:hasDecisionRule`; the rule specifies a choice under stated information and uncertainty assumptions. Using a decision rule does not make a construction a feedback composition. A model whose behavior is itself a decision rule, such as a single goal-seeking subsystem, references the rule directly with `rso:hasConstructiveSpecification`. Feedback is not merely a drawn loop: its timing, state and solution conditions matter to whether the resulting relation is well-defined. OWL records these specifications but does not solve the feedback equations or check existence and uniqueness of solutions.

> ### Thermostat Example Continued ###
> Developing the above simple example further, instead of examining a single relation (ambient room temperature and the heating of air in the room), the theory allows for the combination of two relations that share a variable.
> * Controller `S1(a, w)`: relates the ambient room temperature `a ∈ {cold, hot}` to the thermostat switch command `w ∈ {on, off}`.
> `S1 = {(cold, on), (hot, off)}`
> * Heater `S2(w, h)`: relates the thermostat switch command `w` to the heating of air in the room `h ∈ {heating, idle}`.
> `S2 = {(on, heating), (off, idle)}`
>
> The switch `w` is the internal variable as it is an output of `S1` and an input to `S2`.
>
> #### Composition and Construction ####
> To get the overall system (ambient room temperature as input, and heating of air in the room as an output), apply the rule:
> 
> `S(a, h) ⇔ ∃w [S1(a, w) ∧ S2(w, h)]`
> 
> You keep only the pairs where the two parts agree on `w`, then drop `w`:
>
> | a | w (matched) | h | Keep? |
> | --- | --- | --- | --- |
> | cold	| on	| heating	| ✓ |
> | hot	| off	| idle	| ✓ |
> | cold	| on	| idle	| ✗ (heater disagrees) |
> | hot	| off	| heating	| ✗ (heater disagrees) |
>
> 
> We can therefore demonstrate that the composition of `S1` and `S2` is `S = {(cold, heating), (hot, idle)}` **which is the same as our earlier declaration.**
> 
> RSO terms map onto this concept as follows:
> 
> `rso:CompositionSpecification` is the recipe "join `S1` (Controller) and `S2` (Heater) on `w` (switch), then hide `w`", where `rso:hasOperandRelation` points to `S1` and `S2`.
> The switch `w` is internal and is needed to build `S` but is not visible at the boundary `(a, h)`. If you needed extra internal memory, such as the last switch state to give the thermostat hysteresis, that would be a `rso:AuxiliaryStateCoordinate`, referenced by `rso:usesAuxiliaryState`.
> 
>  #### Feedback ####
> So far the relation, `S`, has been linear. Now the theory introduces feedback by introducing another relation, `S3`, which is the room in which the heater and thermostat reside. It is modeled as:
> 
> `S3(h, a): S3 = {(heating, hot), (idle, cold)}`
> 
> This forms a cycle: `a → w → h → a`. A naive approach treats the cycle as one more static join:
> 
> `S(a) ⇔ ∃w, h [S1(a, w) ∧ S2(w, h) ∧ S3(h, a)]`
> 
> Check both candidate values of `a`:
> 
> `a = cold` gives `w = on`, then `h = heating`, then `a = hot`. This contradicts `a = cold`.
> Likewise, `a = hot` gives `w = off`, then `h = idle`, then `a = cold`. This also contradicts the initial condition.
> 
> The result is `S = ∅`. The feedback loop diagram looks fine, but the relation is empty.
> 
> The fix is to make timing explicit. Temperature *now* determines the switch *now*, and that determines the temperature *next*:
> 
> `S(a_k, a_{k+1}) ⇔ ∃w, h [S1(a_k, w) ∧ S2(w, h) ∧ S3(h, a_{k+1})]` giving `S = {(cold, hot), (hot, cold)}`
> 
> That describes a well-defined oscillation. Whether a feedback relation has any solution, exactly one, or many depends on these timing and state choices.
> 
> How this maps onto RSO:
> 
> `rso:FeedbackCompositionSpecification` records the cyclic composition together with its timing and state assumptions.
> `rso:DecisionRuleSpecification`, reached via `rso:hasDecisionRule`, is the controller's rule: "if ambient room temperature is cold, switch on". It is a choice made under stated information assumptions. E.g. the controller senses the room temperature, not the true ambient room temperature.
> OWL can store all of this, but it cannot tell you that the static version is empty or that the timed version oscillates.

## 3. From admissible behavior to goals: G, T and R

A relation answers **what behavior is possible or permitted**. A goal answers **whether a behavior meets a criterion**. These are distinct questions. RSO represents Mesarovic's goal structure with `rso:GoalSpecification` and three connected specifications:

1. **`G` performance mapping** (`rso:PerformanceMapping`, `rso:hasPerformanceMapping`): maps a modeled behavior or tuple to a performance value, such as elapsed reversal time.
2. **`T` reference mapping** (`rso:ReferenceMapping`, `rso:hasReferenceMapping`): maps the relevant context to a reference value or target, such as a context-dependent time limit.
3. **`R` satisfaction relation** (`rso:SatisfactionRelationSpecification`, `rso:hasSatisfactionRelation`): states which pairs of performance and reference values count as satisfactory.

For behavior `b` and context `c`, the conceptual test is **`(G(b), T(c)) ∈ R`**. Thus `G` measures, `T` supplies the comparison reference, and `R` defines the comparison semantics. A threshold is not itself a performance observation, and a performance number is not itself a pass/fail verdict. `rso:hasContextDomain` and `rso:hasPerformanceDomain` identify the relevant domains. A goal states what should be the case, so `rso:GoalSpecification` is directive information content (CCO `ont00000965`) whether or not it is used for acceptance. `rso:AcceptanceCriterion` is the specialization of a goal used to prescribe acceptance.

> ### Thermostat Example Continued ###
> The composite relation tells us what the thermostat can do yet it cannot tell us whether that is good enough. The Systems Theory then provides the concept of a goal to address that question.
>
> First, let
> - `B` be the set of behaviors (here, the traces the system relation allows),
> - `C` be the context domain `(rso:hasContextDomain)`,
> - `P` be the performance domain `(rso:hasPerformanceDomain)`,
> - `Q` be the reference domain, the set of values a target can take.
> 
> **A behavior**. Take a behavior `b` to be a trace of room temperature over four time steps. The timed relation allows exactly two such traces:
>
> `b₁ = (cold, hot, cold, hot)`
> `b₂ = (hot, cold, hot, cold)`
> 
> A trace like `(hot, hot, hot, hot)` is not in the relation as the thermostat cannot produce it.
> 
> **A context**. Let the context `c` be occupancy, `c ∈ {occupied, away}`.
> 
> #### The goal triple (G, T, R) ####
> 
> | Part | Definition | Informal Definition | Example values |
> | --- | --- | --- |
> | `G` performance mapping | `G : B → P` which gives `p = G(b)` for a behavior `b ∈ B`. | Performance Mapping is the mapping between possible behaviors to possible performances. `G` **reports what happened**. | Number of steps where `a = hot`, e.g. `G(b₁) = 2, G(b₂) = 2` |
> | `T` reference mapping | `T : C → Q` which gives `r = T(c)` for a context `c ∈ C` | Reference Mapping is the mapping between possible contexts to possible domain values. `T` **decides what is required**. | Required number of hot steps for the context, e.g. `T(occupied) = 3, T(away) = 0` |
> | `R` satisfaction relation | `R ⊆ P × Q` which gives the set of pairs `(p, r)` that count as satisfactory | Satisfaction relation establishes a subset of the possible combination of performances and references which are satisfactory. `R` **decides whether what happened meets the requirement**. | Room is hot for 2 instances whilst `T(away) = 0`, which is included in R (i.e. satisfactory); Room is hot for 2 instances whilst `T(occupied) = 3`, which is not included in R (i.e not satisfactory) |
>
> 
> **The domains**
> `rso:hasPerformanceDomain` is `{0, 1, 2, 3, 4}`.
> `rso:hasContextDomain` is `{occupied, away}`.
> 
> **The test `(G(b), T(c)) ∈ R`**
> 
> | Behavior | Context | `G(b)` | `T(c)` | In `R`? |
> | --- | --- | --- | --- | --- |
> | `b₁` | occupied | 2 | 3 | ✗ fails |
> | `b₁` | away | 2 | 0 | ✓ satisfies |
> | `b₂` | occupied | 2 | 3 | ✗ fails |
> | `b₂` | away | 2 | 0 | ✓ satisfies |
> 
> #### What the example shows #### 
>
> **Possible but failing**. `b₁` is a possible composite relation, or possible behavior, but it fails the goal when the room is empyt. Being in the relation is not the same as being acceptable.
> **Satisfying but impossible**. `(hot, hot, hot, hot)` would give `G = 4` and pass in every context, however it is not in the relation, so the goal cannot make it happen. Being acceptable is not the same as being possible.
> **Same behavior, different verdict.** `b₁` passes when the room is empty and fails when it is occupied. The context changes the reference `T(c)`. It does not change the behavior.
>
> Three concepts here that are important:
> 1) Performance values by themselves indicate neither a pass nor a fail.
> 2) Reference values are not observed.
> 3) Changing satisfying behavior with different reference values can lead to different verdicts without any change to Performance or Reference values.
>
> ### Prescriptive goals and model-wide verdicts ###
>
> Stated as a requirement, the goal becomes an `rso:AcceptanceCriterion`: "When occupied, the room shall be hot in at least 3 of every 4 steps."
>
> A verdict on one trace is not a verdict on the model. To accept the thermostat model in the occupied context, every behavior its predicted relation allows would have to satisfy the criterion. Here both allowed traces give `G = 2`, so the whole model fails, not just one unlucky run.
>
> The fix is to change the system, not the goal. For example, adding hysteresis through an `rso:AuxiliaryStateCoordinate` (remembering the previous switch state) gives a new relation whose traces can stay hot longer. You then re-evaluate the same `(G, T, R)` against it.
>
> ### Mapping to RSO ###
>
> `rso:GoalSpecification` is the whole triple.
> `rso:hasPerformanceMapping` points to `G` (count hot steps).
> `rso:hasReferenceMapping` points to `T` (occupancy to required count).
> `rso:hasSatisfactionRelation` points to `R = { (p, r) : p ≥ r }`.

## 4. Model, prediction, observation and assessment are not interchangeable

`rso:PredictiveRelationSpecification`, `rso:ObservedRelationSpecification`, and `rso:PrescribedRelationSpecification` distinguish modeled possibilities, tuples interpreted from observations, and permitted behavior. In CCO terms, an observed relation is descriptive information content (`ont00000853`), like a trace, and a prescribed relation is directive (`ont00000965`); a predictive relation is neither and stays generic information content (`ont00000958`). Descriptive and directive content are disjoint. CCO declares this, and the core restates it so that it holds without the CCO import: nothing can be both a record of what happened and a statement of what should happen. These are distinct specializations of `rso:RelationSpecification`; the same tuple may appear in more than one without collapsing their meanings.

`rso:TraceRecord` describes a history; `rso:ObservedTrace` and `rso:SimulatedTrace` distinguish the provenance of that history. A trace can be encoded as a tuple with `rso:encodesTraceAsTuple`. `rso:AssessmentRecord` links an acceptance criterion (`rso:usesCriterion`) to a trace (`rso:evaluatesTrace`) or model (`rso:evaluatesModel`) and records an outcome (`rso:hasOutcome`: `Pass`, `Fail`, `InsufficientEvidence`, or `NotApplicable`). An observed tuple may be consistent with a predictive relation and still fail a prescribed goal. Conversely, one passing trace cannot establish that *all* behaviors of a model satisfy the goal.

## 5. Optional grounding in the physical world

`rso:GroundingSpecification` and `rso:CoordinateGrounding` state how a modeled coordinate is interpreted or measured. An `rso:ObservedTrace` may reference the BFO process it records using `rso:groundedOccurrence`. This keeps a **record of an occurrence** distinct from the **occurrence itself**, and both distinct from a **relation specification**. Physical grounding is optional: the relational model remains meaningful before an implementation exists. Grounding does not by itself demonstrate that all relevant physical participants, boundaries or conditions have been captured.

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
