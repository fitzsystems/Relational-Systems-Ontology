# Relational Systems Ontology (RSO)

RSO is an ontology and a VS Code extension for specifying system architecture, modeling behavior as mathematical relations, and describing STPA control structures. It keeps three claims separate: **what a design specifies**, **what a model predicts or permits**, and **what a realized system actually does**. The train-door examples show why this matters: issuing a reversal command is not the same as reversing the door, and an observed reversal can still fail an acceptance criterion.

## Start here

| If you want to… | Start with |
| --- | --- |
| Author a model in the SysML-like notation, stored as Turtle or as `.rso` | Install [RSO Model Editor.vsix](visual-code-extensions/RSO%20Model%20Editor.vsix), displayed in VS Code as **RSO Modeler** (0.3.0). |
| Check that a model is a well-formed Mesarovic system | Run **RSO: Evaluate Model** in Modeler, or `node cli.js <model.ttl>` from its folder. See [Evaluate a model](#evaluate-a-model). |
| Inspect the formal STPA assertions or run graph validation | Open the [train-door Turtle example](examples/rso-train-door-example.ttl) with the ontology imports resolved. |

## Repository contents

| File | Purpose |
| --- | --- |
| [`model/rso-core.ttl`](model/rso-core.ttl) | Mathematical models, coordinate signatures, value domains, tuples, composition, goals, traces, assessments, and optional physical grounding. Includes the domain expression language and completeness declaration read by the evaluator, and a fictional late-reversal assessment. |
| [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) | Architecture module and optional STPA control-structure view (draft 0.2.0). Design vocabulary for component usages, endpoints, contracts, connections, exchanges, delegation, and composition bindings; STPA vocabulary for control roles, loops, control actions, feedback, and process-state correspondence; and the SHACL shapes for both. Imports the core. Replaces the former `rso-stpa-view.ttl`, which has been merged into it. |
| [`examples/rso-train-door-example.ttl`](examples/rso-train-door-example.ttl) | RDF assertions for an illustrative train-door control structure. Imports the architecture module, which includes the STPA view. |
| [`examples/rso-stpa-view.rso`](examples/rso-stpa-view.rso) | Textual train-door architecture for Modeler. Its `// @stpa` annotations were written for the retired STPA preview extension, and Modeler treats them as ordinary comments. |
| [`visual-code-extensions/`](visual-code-extensions/) | The installable Modeler package, `RSO Model Editor.vsix`. Modeler 0.3.0 edits `.ttl` files in the notation, still supports `.rso` files with Turtle export, and includes the well-formedness evaluator. It includes a starter demonstrating subsystem delegation and a sampling transfer relation. |

## Major design decisions

1. **Start with the mathematical relation.** Following Mesarovic, a system model specifies a relation over a signature of coordinates. A terminal model partitions its coordinates into inputs and outputs, with a relation `S ⊆ X × Y`; it need not assign exactly one output per input. The model is information content, not the physical system or the abstract set itself.
2. **Keep design, realization, and evidence distinct.** BFO and CCO provide the ontological foundation. NASA’s performer–disposition–process pattern is optional grounding for a physical implementation. An architecture can be specified before anything is installed. A trace describes a process; it is not the process.
3. **Distinguish possible, observed, and prescribed behavior.** A predicted trace can be observed and still fail a criterion. Mesarovic’s `(G, T, R)` separates the performance measure, context-dependent reference, and satisfaction relation. A trace-level verdict is not a model-wide acceptance claim.
4. **Separate endpoints, contracts, and topology.** An endpoint belongs to a particular usage of a reusable component definition. Its interface contract describes permitted interactions. A connection joins at least two distinct endpoints in one architecture scope; sharing a bus does not imply that every participant exchanges with every other participant.
5. **Make exchanges explicit.** One exchange type separates **what is transferred** from **how it is transferred**. An `ExchangeParticipation` assigns a role per exchange, not permanently to the endpoint. The same endpoint can consume obstruction feedback and produce a reversal command.
6. **Respect subsystem boundaries.** Cross-subsystem connections use exposed boundary endpoints. Delegation only exposes an internal endpoint while preserving the relevant contract semantics. Encoding changes, buffering, or other transformations that affect those semantics belong in a separate behavior relation.
7. **Bind architecture to behavior explicitly.** For an exchange used in a composition, bind each participation to a coordinate of a declared operand relation. Declare exactly one transfer option for that use: an explicit identity assumption or a transfer relation. An architecture-only exchange can remain unbound. The Modeler starter uses a sampling relation rather than equating timestamped sensor events with controller Boolean samples.
8. **Add STPA as a view over the same architecture.** Assign control roles to existing usages and use existing exchange participations for control and feedback paths. Pair the controller’s estimate with a distinct modeled process-state coordinate without asserting equality. The STPA vocabulary ships in the architecture module but is optional: its shapes target only STPA instances, so architecture-only models need no STPA view. It covers the control-structure step, not a complete STPA analysis.
9. **Use different tools for different checks.** OWL defines meaning; SHACL checks the authored graph; a separate relational evaluator checks the mathematics. Its first part checks that each relation is a well-formed system `S ⊆ X₁ × … × Xₙ`. Composition, coverage and goal evaluation are not implemented yet. Editor diagnostics are not OWL reasoning or SHACL validation.
10. **Evaluate only what is declared.** A formal expression is read only if it declares its expression language. Listed tuples are a lower bound on a relation unless it is declared complete. Where a check needs what is not declared, the result is *insufficient evidence*, never a guess.

The architecture vocabulary is inspired by the Systems Attribute Ontology ([SAO](https://github.com/kmokos/requirements-ontology)), not an import of it. The textual notation borrows SysML v2’s definition-and-usage style, not its grammar or metamodel. See [References.md](References.md) for the sources and standards.

## Use the VS Code tools

### Install the VSIX package

1. Clone the repository or use **Code → Download ZIP** on GitHub and extract the repository ZIP. Keep the `.vsix` file intact.
2. Open **Visual Studio Code desktop 1.85 or later**, not Visual Studio IDE. Open the Command Palette with `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS).
3. Run **Extensions: Install from VSIX…** and select `visual-code-extensions/RSO Model Editor.vsix`. It appears as **RSO Modeler** and replaces an installed 0.1.0.
4. If you installed **RSO STPA Preview** from an earlier version of this repository, it is no longer maintained. You can uninstall it from the Extensions view.

### Author a model stored as Turtle

The `.ttl` file is the only file on disk. Any text editor shows raw Turtle, and VS Code with Modeler also shows it in the SysML-like notation.

1. Run **RSO: New Model (Turtle)**. Choose an empty model or the train-door starter, a `.ttl` location, and a stable, unique HTTP(S) model IRI without a fragment.
2. To edit any existing `.ttl`, open it and click **RSO: Open Turtle as Model** in the editor title bar, or right-click the file in the Explorer. **RSO: Open Underlying Turtle** shows the raw file beside the view.
3. Edit in the notation and resolve any errors in **Problems**. **Save** writes the change to the `.ttl`:
   - Only RSO specification triples are rewritten. All other triples, including STPA assertions and annotations, are kept unchanged. Elements the notation cannot show faithfully stay as Turtle and are listed at the top of the view.
   - A save that changes no triple leaves the file byte-for-byte unchanged. Otherwise the file is rewritten as grouped Turtle, keeping its leading comments and prefixes.
   - Existing elements keep their IRIs. A renamed element is saved with a new IRI, and Modeler warns which elements were re-minted and which kept triples still point at the old IRIs.

### Author an `.rso` file and export Turtle

1. Run **RSO: New Train-Door Model** and save the starter as a `.rso` file. It demonstrates a train-level close request delegated at the doorway boundary and a local detection exchange used in a composition.
2. Edit the model and resolve any errors in **Problems**. For a new model, start with component definitions and contracts, then add usages, endpoints, connections, and exchanges. Add relations, composition bindings, and goals as needed.
3. With the `.rso` editor active, run **RSO: Export Turtle**. Enter a stable, unique HTTP(S) model IRI without a fragment and save the `.ttl` file. Reuse that IRI on later exports of the same model if you want its identifiers to remain stable. The exported graph imports the architecture ontology. The exported file can then be edited with **RSO: Open Turtle as Model**.

### Work with STPA content

STPA control structures are stated in Turtle, using the STPA vocabulary in the architecture module. See [`examples/rso-train-door-example.ttl`](examples/rso-train-door-example.ttl). Modeler does not show or edit them:

- **The Turtle model view** keeps STPA triples unchanged on every save. Opening the `.ttl` example as a model shows its architecture in the notation and lists the STPA-only relations it keeps as Turtle.
- **Export Turtle** ignores `// @stpa` comments in `.rso` files.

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
- **In VS Code:** run **RSO: Evaluate Model** from the editor title bar or the Command Palette. It works on an `.rso` file, on a Turtle model view including unsaved edits, and on a raw `.ttl` file. Findings appear in **Problems** at the relation, coordinate or tuple concerned, and the full report appears in the **RSO Evaluation** output.
- **On the command line:** run `node cli.js <model.ttl | model.rso>` with Node.js 18 or later, from the extracted Modeler source or the installed extension folder. Add `--json` for machine-readable output, `--verbose` to list passing items, or `--strict` to treat insufficient evidence as failure. The exit code is 0 for no failures, 1 for a failure, and 2 for unreadable input.

**Limits.** The evaluator reads the authored triples of one file, without OWL reasoning or imports. It does not compute compositions or feedback, check coverage of the input set, or evaluate `(G, T, R)` goals. A pass means the specification is a well-formed relation, not that the relation is correct or that a design satisfies anything. The core example's two relations pass once its domains are declared. The STPA example's relations are general, with undeclared domains, so they give insufficient evidence.

## Use the ontology in an RDF/OWL tool

1. Configure your tool’s local IRI mappings before loading the example. The `example.org` IRIs are draft identifiers, not download locations.

   | Ontology IRI | Local file |
   | --- | --- |
   | `https://example.org/rso` | [`model/rso-core.ttl`](model/rso-core.ttl) |
   | `https://example.org/rso/architecture` | [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) |

   The architecture module now contains the STPA view. The `https://example.org/rso/stpa` ontology IRI is retired; the `stpa:` namespace (`https://example.org/rso/stpa#`) and all architecture and STPA term IRIs are unchanged. Update graphs that import `https://example.org/rso/stpa` to import `https://example.org/rso/architecture` instead. Until a graph is migrated, map the retired IRI to [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) as well.

2. Resolve the core’s external imports, **BFO 2020** and the **CCO 2.2 Information Entity and Artifact Ontologies**, plus their transitive imports. If the tool cannot resolve them online, download the matching artifacts from the upstream sources in [Third-Party-Licenses.md](Third-Party-Licenses.md) and map the exact import IRIs to local files. The two direct CCO import IRIs in the core use the `2026-08-13` version path.
3. Open [`examples/rso-train-door-example.ttl`](examples/rso-train-door-example.ttl) for the full import chain: **example → architecture (with STPA view) → core → BFO/CCO**. For an ordinary Modeler export, start with the exported graph and its architecture import instead.
4. For validation, use a **SHACL processor with SPARQL constraint support**. Supply the authored instance graph as data, make the relevant vocabulary and subclass declarations available, and load [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) as the shapes graph; it holds both the architecture and the STPA shapes. Do not rely on OWL-generated fillers to supply missing authored values. For a negative test, remove one path participation from a copy of the STPA example and check that validation reports the missing link.

## Status, license, and support

The ontology and tools are drafts. The examples are hypothetical, not installed configurations, measured project data, rail requirements, or safety findings. The tools do not simulate the system, compute compositions, evaluate goals, establish timing or safety, perform a complete STPA analysis, or import/export SysML. A successful export or SHACL check does not establish that a requirement is satisfied.

RSO and its VS Code tooling are proprietary and available free of charge under [LICENSE.md](LICENSE.md). Consult that file for the permitted uses and restrictions. Imported components retain their own licenses, listed in [Third-Party-Licenses.md](Third-Party-Licenses.md). For questions or bug reports, use the [repository issue tracker](https://github.com/fitzsystems/Relational-Systems-Ontology/issues).
