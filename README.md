# Relational Systems Ontology (RSO)

RSO is an ontology and a VS Code extension for specifying system architecture, modeling behavior as mathematical relations, and describing STPA control structures. It keeps three claims separate: **what a design specifies**, **what a model predicts or permits**, and **what a realized system actually does**. The train-door examples show why this matters: issuing a reversal command is not the same as reversing the door, and an observed reversal can still fail an acceptance criterion.

## Start here

| If you want to… | Start with |
| --- | --- |
| Understand the theory behind the core | Read the [RSO Core guide](model/rso-core-readme.md). It walks through Mesarovic's relations, composition, feedback and `(G, T, R)` goals with a worked thermostat example. |
| Author a model in the SysML-like notation, stored as Turtle | Install [`RSO-Model-Editor.vsix`](visual-code-extensions/RSO-Model-Editor.vsix), displayed in VS Code as **RSO Modeler** (0.3.0). |
| Check that a model is a well-formed Mesarovic system | Run **RSO: Evaluate Model** in Modeler, or `node cli.js <model.ttl>` from its folder. See [Evaluate a model](#evaluate-a-model). |
| Inspect the formal STPA assertions or run graph validation | Open the [train-door Turtle example](examples/rso-train-door-example.ttl) with the ontology imports resolved. See [Use the ontology in an RDF/OWL tool](#use-the-ontology-in-an-rdfowl-tool). |

## Repository contents

| Path | Purpose |
| --- | --- |
| [`model/rso-core.ttl`](model/rso-core.ttl) | RSO Core, draft 0.3.1. Relational system models, terminal input–output models, coordinate signatures, value domains, tuples, composition and feedback, decision rules, `(G, T, R)` goals, traces, assessments, and optional physical grounding. New in 0.3.0: **coordinate slots**, which carry each coordinate's index and terminal role per signature, replacing `rso:InputCoordinate` and `rso:OutputCoordinate` (a breaking change). New in 0.2.0: **time systems** (time sets, trajectory domains, time-invariant and nonanticipatory relations). Also includes the RSO domain expression language and completeness declaration read by the evaluator. |
| [`model/rso-core-readme.md`](model/rso-core-readme.md) | Explanatory guide to the core: how its classes and properties map to Mesarovic's theory, with a thermostat example of relations, composition, feedback and goals. It adds no axioms; the `.ttl` is the source of truth. |
| [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) | Architecture module and optional STPA control-structure view (draft 0.3.0). Design vocabulary for component usages, endpoints, contracts, connections, exchanges, delegation, and composition bindings; STPA vocabulary for control roles, loops, control actions, feedback, and process-state correspondence; and the SHACL shapes for both. Imports the core. Replaces the former `rso-stpa-view.ttl`, which has been merged into it. |
| [`model/catalog-v001.xml`](model/catalog-v001.xml) | Protégé-style XML catalog for the `model/` folder. It declares a folder repository only; it does not yet map the RSO import IRIs, so add the mappings in [step 1 below](#use-the-ontology-in-an-rdfowl-tool) in your tool. |
| [`examples/rso-train-door-example.ttl`](examples/rso-train-door-example.ttl) | RDF assertions for an illustrative train-door control structure, including STPA control roles, paths and a process-state correspondence. Imports the architecture module, which contains the STPA view (see [Identifiers](#identifiers)). |
| [`visual-code-extensions/RSO-Model-Editor.vsix`](visual-code-extensions/RSO-Model-Editor.vsix) | The installable Modeler package, 0.3.0. It edits `.ttl` files in the notation, supports `.rso` files with Turtle export, and includes the well-formedness evaluator and its command-line interface. Its train-door starter (shipped inside the package as `train-door.rso` and `train-door.ttl`) demonstrates subsystem delegation and a sampling transfer relation. |
| [`References.md`](References.md) | IEEE-style bibliography: Mesarovic, BFO, CCO, the NASA report, SAO, SysML v2, the STPA Handbook, OWL 2, Turtle and SHACL. |
| [`Third-Party-Licenses.md`](Third-Party-Licenses.md) | Licenses of the imported ontology artifacts (BFO 2020, CCO 2.2) and notes on references that are not imported. |
| [`LICENSE.md`](LICENSE.md) | RSO's own license terms. |

## Major design decisions

1. **Start with the mathematical relation.** Following Mesarovic, a system model specifies a relation over a signature of coordinates. A terminal model partitions its coordinates into inputs and outputs, with a relation `S ⊆ X × Y`; it need not assign exactly one output per input. The model is information content, not the physical system or the abstract set itself.
2. **Treat time as a specialization, not a default.** A time system is a relational model whose coordinates take whole trajectories over one declared time set, so that a terminal time system specifies `S ⊆ Aᵀ × Bᵀ`. Its time set is distinct from a goal's reference mapping `T`. Time invariance and nonanticipation (causality) are declarations for an evaluator to check, not inferences. SHACL shapes in the core reject either declaration on a relation whose coordinates are not all trajectories over one time set, and reject nonanticipation on a signature without input and output slots. A time-system model declares exactly one time set, and every trajectory domain in its signature and its relations' signatures must be over it.
3. **Keep design, realization, and evidence distinct.** BFO and CCO provide the ontological foundation. Grounding in a physical implementation is optional. An architecture can be specified before anything is installed. A trace describes a process; it is not the process.
4. **Distinguish possible, observed, and prescribed behavior.** A predicted trace can be observed and still fail a criterion. Mesarovic's `(G, T, R)` separates the performance measure, context-dependent reference, and satisfaction relation. A trace-level verdict is not a model-wide acceptance claim.
5. **Separate endpoints, contracts, and topology.** An endpoint belongs to a particular usage of a reusable component definition. Its interface contract describes permitted interactions. A connection joins at least two distinct endpoints in one architecture scope; sharing a bus does not imply that every participant exchanges with every other participant.
6. **Make exchanges explicit.** One exchange type separates **what is transferred** from **how it is transferred**. An `ExchangeParticipation` assigns a role per exchange, not permanently to the endpoint. The same endpoint can consume obstruction feedback and produce a reversal command.
7. **Respect subsystem boundaries.** Cross-subsystem connections use exposed boundary endpoints. Delegation only exposes an internal endpoint while preserving the relevant contract semantics. Encoding changes, buffering, or other transformations that affect those semantics belong in a separate behavior relation.
8. **Bind architecture to behavior explicitly.** For an exchange used in a composition, bind each participation to a coordinate of a declared operand relation. Declare exactly one transfer option for that use: an explicit identity assumption or a transfer relation. An architecture-only exchange can remain unbound. The Modeler starter uses a sampling relation rather than equating timestamped sensor events with controller Boolean samples.
9. **Add STPA as a view over the same architecture.** Assign control roles to existing usages and use existing exchange participations for control and feedback paths. Pair the controller's estimate with a distinct modeled process-state coordinate without asserting equality. The STPA vocabulary ships in the architecture module but is optional: its shapes target only STPA instances, so architecture-only models need no STPA view. It covers the control-structure step, not a complete STPA analysis.
10. **Use different tools for different checks.** OWL defines meaning; SHACL checks the authored graph; a separate relational evaluator checks the mathematics. Its first part checks that each relation is a well-formed system `S ⊆ X₁ × … × Xₙ`. Composition, coverage and goal evaluation are not implemented yet. Editor diagnostics are not OWL reasoning or SHACL validation.
11. **Evaluate only what is declared.** A formal expression is read only if it declares its expression language. Listed tuples are a lower bound on a relation unless it is declared complete. Where a check needs what is not declared, the result is *insufficient evidence*, never a guess.

The architecture vocabulary is inspired by the Systems Attribute Ontology ([SAO](https://github.com/kmokos/requirements-ontology)), not an import of it. The textual notation borrows SysML v2's definition-and-usage style, not its grammar or metamodel. See [References.md](References.md) for the sources and standards, and the [RSO Core guide](model/rso-core-readme.md) for how the core maps to Mesarovic's theory.

## Use the VS Code tools

### Install the VSIX package

1. Clone the repository or use **Code → Download ZIP** on GitHub and extract the repository ZIP. Keep the `.vsix` file intact.
2. Open **Visual Studio Code desktop 1.85 or later**, not Visual Studio IDE. Open the Command Palette with `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS).
3. Run **Extensions: Install from VSIX…** and select `visual-code-extensions/RSO-Model-Editor.vsix`. It appears as **RSO Modeler** and replaces an installed 0.1.0 or 0.2.0.
4. If you installed **RSO STPA Preview** from an earlier version of this repository, it is no longer maintained. You can uninstall it from the Extensions view.

### Author a model stored as Turtle

The `.ttl` file is the only file on disk. Any text editor shows raw Turtle, and VS Code with Modeler also shows it in the SysML-like notation.

1. Run **RSO: New Model (Turtle)**. Choose an empty model or the train-door starter, a `.ttl` location, and a stable, unique HTTP(S) model IRI without a fragment.
2. To edit any existing `.ttl`, open it and click **RSO: Open Turtle as Model** in the editor title bar, or right-click the file in the Explorer. **RSO: Open Underlying Turtle** shows the raw file beside the view.
3. Edit in the notation and resolve any errors in **Problems**. **Save** writes the change to the `.ttl`:
   - Only RSO specification triples are rewritten. All other triples, including STPA assertions and annotations, are kept unchanged. Elements the notation cannot show faithfully stay as Turtle and are listed at the top of the view.
   - A save that changes no triple leaves the file byte-for-byte unchanged. Otherwise the file is rewritten as grouped Turtle, keeping its leading comments and prefixes.
   - Existing elements keep their IRIs. A renamed element is saved with a new IRI, and Modeler warns which elements were re-minted and which kept triples still point at the old IRIs.
   - A save is refused while there are errors, or if the `.ttl` changed on disk after you opened the view.

### Author an `.rso` file and export Turtle

1. Run **RSO: New Train-Door Model** and save the starter as a `.rso` file. It demonstrates a train-level close request delegated at the doorway boundary and a local detection exchange used in a composition.
2. Edit the model and resolve any errors in **Problems**. For a new model, start with component definitions and contracts, then add usages, endpoints, connections, and exchanges. Add relations, composition bindings, and goals as needed.
3. With the `.rso` editor active, run **RSO: Export Turtle**. Enter a stable, unique HTTP(S) model IRI without a fragment and save the `.ttl` file. Reuse that IRI on later exports of the same model if you want its identifiers to remain stable. The exported graph imports the architecture ontology. The exported file can then be edited with **RSO: Open Turtle as Model**.

### Work with STPA content

STPA control structures are stated in Turtle, using the STPA vocabulary in the architecture module. See [`examples/rso-train-door-example.ttl`](examples/rso-train-door-example.ttl). Modeler does not show or edit them; the Turtle model view keeps STPA triples unchanged on every save. Opening the example as a model shows its architecture in the notation and lists the STPA-only relations it keeps as Turtle.

To author or inspect STPA assertions, edit the Turtle directly. Use **RSO: Open Underlying Turtle** to open it beside a model view, then validate it with the architecture module's SHACL shapes.

## Evaluate a model

The evaluator checks, for every relation specification and system model in a graph, that it denotes a system in Mesarovic's sense: a relation `S ⊆ X₁ × … × Xₙ` over the coordinates of one signature, and for a terminal model `S ⊆ X × Y`. It reports each check with the core's outcomes: **Pass**, **Fail**, **Insufficient evidence** or **Not applicable**.

| Check | Fails when |
| --- | --- |
| R1 Signature | A relation has no signature, several, or one with no coordinates. |
| R2 Coordinate order | Coordinate indexes are missing, repeated, or not exactly 1..n. |
| R3 Coordinate kinds | A coordinate is typed as more than one of input, output and auxiliary state. |
| R4 Value domains | A coordinate does not have exactly one value domain. |
| R5 Formal domains | A declared RSO domain expression is invalid. An undeclared one gives insufficient evidence. |
| R6 Relation kind | A relation is declared more than one of predictive, observed and prescribed. |
| R7 Tuple structure | A tuple misses a coordinate, assigns one twice, or binds a coordinate outside the signature. |
| R8 Tuple values | A value lies outside its coordinate's declared domain. |
| M1 Model signature | A model has no single signature with coordinates. |
| M2 Signature agreement | A model has no relation, or a relation uses a different signature. |
| M3 Terminal partition | A terminal model lacks inputs or outputs, or has any other kind of coordinate. |

**Declare domains to make values checkable.** Give a value domain an `rso:formalExpression` and `rso:expressionLanguage rso:RSODomainLanguage`. The language covers finite sets `{high, low, off}`, `integer` or `decimal` with an optional interval such as `[0, 5]` or `(0, *)`, `boolean` and `string`. In Modeler's notation, write the expression after the description:

```
relation observed PumpTrace {
  complete;
  in demand : "Demand level" = {high, low, off};
  out rate : "Flow rate in L/s" = decimal [0, 5];
  tuple (demand = "high", rate = 1.5);
}
```

`complete;` types the relation `rso:CompleteRelationSpecification`: the listed tuples are then all of `S`. Without it they are a lower bound, and an empty listing leaves `S` unspecified rather than empty.

**Run it.**
- **In VS Code:** run **RSO: Evaluate Model** from the editor title bar, the Explorer context menu or the Command Palette. It works on an `.rso` file, on a Turtle model view including unsaved edits, and on a raw `.ttl` file. Findings appear in **Problems** at the relation, coordinate or tuple concerned, and the full report appears in the **RSO Evaluation** output. Results clear when you edit; run the command again.
- **On the command line:** run `node cli.js <model.ttl | model.rso>` with Node.js 18 or later. `cli.js` is in the installed extension folder (for example `~/.vscode/extensions/rso-local.rso-modeler-0.3.0/`), or in the `extension/` folder of the `.vsix`, which is a ZIP archive. Add `--json` for machine-readable output, `--verbose` to list passing items, or `--strict` to treat insufficient evidence as failure. The exit code is 0 for no failures, 1 for a failure (or insufficient evidence with `--strict`), and 2 for unreadable input.

**Limits.** The evaluator reads the authored triples of one file, without OWL reasoning or imports. It recognizes only the former `rso:` namespaces, so it does not yet read graphs that use the current identifiers (see [Identifiers](#identifiers)). It does not compute compositions or feedback, check coverage of the input set, or evaluate `(G, T, R)` goals, and it does not yet check the time-system declarations added in core 0.2.0 (common time sets, trajectory domains, time invariance, nonanticipation). A pass means the specification is a well-formed relation, not that the relation is correct or that a design satisfies anything. The Modeler train-door starter passes the checks. The STPA example's relations are general, with undeclared domains and no listed tuples, so they give insufficient evidence for R5 and are not applicable for R7 and R8.

## Identifiers

All RSO identifiers are under `https://fitzgeraldsystems.com/ontology/rso/`:

| File | Ontology IRI | Version IRI | Imports | Namespaces it defines |
| --- | --- | --- | --- | --- |
| `model/rso-core.ttl` | `https://fitzgeraldsystems.com/ontology/rso/core` | `https://fitzgeraldsystems.com/ontology/rso/core/0.3.1` | BFO 2020, CCO 2.2 | `rso:` `https://fitzgeraldsystems.com/ontology/rso/core#` |
| `model/rso-arch-ext.ttl` | `https://fitzgeraldsystems.com/ontology/rso/architecture` | `https://fitzgeraldsystems.com/ontology/rso/architecture/0.3.0` | the core | `arch:` `https://fitzgeraldsystems.com/ontology/rso/architecture#`, `stpa:` `https://fitzgeraldsystems.com/ontology/rso/stpa#` |
| `examples/rso-train-door-example.ttl` | `https://fitzgeraldsystems.com/ontology/rso/examples/stpa-door` | none | the architecture module | `ex:` `https://fitzgeraldsystems.com/ontology/rso/examples/stpa-door#` |

These identifiers replace the draft `https://example.org/rso…` IRIs and the GitHub-based core IRIs (`https://github.com/fitzsystems/Relational-Systems-Ontology/blob/main/model/rso-core.ttl` and the `rso:` namespace `https://github.com/fitzsystems/Relational-Systems-Ontology/#`). Update graphs that use the old IRIs before loading them with these files. The term local names are unchanged, so only the namespace part of each IRI changes.

Modeler 0.3.0 still uses the draft namespaces. Its exports and starter models use the `rso:` and `arch:` terms under `https://example.org/rso`. Its evaluator also recognizes only the draft and GitHub `rso:` namespaces. Modeler also writes signatures in the former pattern: `rso:hasCoordinate` straight to coordinate definitions, `rso:coordinateIndex` on the definition, and terminal partitions as `rso:InputCoordinate` and `rso:OutputCoordinate` types. The core now uses coordinate slots instead (see [model/rso-core-readme.md](model/rso-core-readme.md)). Until Modeler is updated, its exports do not match the shapes in `model/rso-core.ttl` and `model/rso-arch-ext.ttl`. Rewrite an export's namespaces and signatures before validating it against these files.

## Use the ontology in an RDF/OWL tool

1. Configure your tool's local IRI mappings before loading the example. [`model/catalog-v001.xml`](model/catalog-v001.xml) does not contain these mappings yet.

   | Import IRI | Local file |
   | --- | --- |
   | `https://fitzgeraldsystems.com/ontology/rso/core` | [`model/rso-core.ttl`](model/rso-core.ttl) |
   | `https://fitzgeraldsystems.com/ontology/rso/architecture` | [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) |

   The architecture module contains the STPA view, and there is no separate STPA ontology IRI. Graphs that imported the retired `https://example.org/rso/stpa` should import `https://fitzgeraldsystems.com/ontology/rso/architecture` instead.

2. Resolve the core's external imports, **BFO 2020** and the **CCO 2.2 Information Entity and Artifact Ontologies**, plus their transitive imports. If the tool cannot resolve them online, download the matching artifacts from the upstream sources in [Third-Party-Licenses.md](Third-Party-Licenses.md) and map the exact import IRIs to local files. The two direct CCO import IRIs in the core use the `2026-08-13` version path.
3. Open [`examples/rso-train-door-example.ttl`](examples/rso-train-door-example.ttl) for the full import chain: **example → architecture (with STPA view) → core → BFO/CCO**. For an ordinary Modeler export, start with the exported graph and its architecture import instead.
4. For validation, use a **SHACL processor with SPARQL constraint support**. Supply the authored instance graph as data, make the relevant vocabulary and subclass declarations available, and load [`model/rso-core.ttl`](model/rso-core.ttl) and [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) together as the shapes graph. The core holds the shapes for coordinate slots, indices and terminal roles; the architecture module holds the architecture and STPA shapes. Do not rely on OWL-generated fillers to supply missing authored values. For a negative test, remove one path participation from a copy of the STPA example and check that validation reports the missing link.

## Status, license, and support

The ontology (core 0.3.1 and architecture module 0.3.0) and Modeler 0.3.0 are drafts. The examples are hypothetical, not installed configurations, measured project data, rail requirements, or safety findings. The tools do not simulate the system, compute compositions, evaluate goals, establish timing or safety, perform a complete STPA analysis, or import/export SysML. A successful export, evaluation or SHACL check does not establish that a requirement is satisfied.

RSO and its VS Code tooling are proprietary and available free of charge under [LICENSE.md](LICENSE.md). Consult that file for the permitted uses and restrictions. Imported components retain their own licenses, listed in [Third-Party-Licenses.md](Third-Party-Licenses.md). For questions or bug reports, use the [repository issue tracker](https://github.com/fitzsystems/Relational-Systems-Ontology/issues).
