# Relational Systems Ontology (RSO)

RSO is an ontology and a set of VS Code tools for specifying system architecture, modeling behavior as mathematical relations, and describing STPA control structures. It keeps three claims separate: **what a design specifies**, **what a model predicts or permits**, and **what a realized system actually does**. The train-door examples show why this matters: issuing a reversal command is not the same as reversing the door, and an observed reversal can still fail an acceptance criterion.

## Start here

| If you want to… | Start with |
| --- | --- |
| Author a model in the SysML-like notation, stored as Turtle or as `.rso` | Install [RSO Model Editor.vsix](visual-code-extensions/RSO%20Model%20Editor.vsix), displayed in VS Code as **RSO Modeler** (0.2.0). |
| Visualize control actions and feedback | Install [RSO STPA Preview.vsix](visual-code-extensions/RSO%20STPA%20Preview.vsix) alongside Modeler and open the [STPA preview example](examples/rso-stpa-view.rso). |
| Inspect the formal STPA assertions or run graph validation | Open the [train-door Turtle example](examples/rso-train-door-example.ttl) with the ontology imports resolved. |

## Repository contents

| File | Purpose |
| --- | --- |
| [`model/rso-core.ttl`](model/rso-core.ttl) | Mathematical models, coordinate signatures, value domains, tuples, composition, goals, traces, assessments, and optional physical grounding. Includes a fictional late-reversal assessment. |
| [`model/rso-arch-ext.ttl`](model/rso-arch-ext.ttl) | Architecture module and optional STPA control-structure view (draft 0.2.0). Design vocabulary for component usages, endpoints, contracts, connections, exchanges, delegation, and composition bindings; STPA vocabulary for control roles, loops, control actions, feedback, and process-state correspondence; and the SHACL shapes for both. Imports the core. Replaces the former `rso-stpa-view.ttl`, which has been merged into it. |
| [`examples/rso-train-door-example.ttl`](examples/rso-train-door-example.ttl) | RDF assertions for an illustrative train-door control structure. Imports the architecture module, which includes the STPA view. |
| [`examples/rso-stpa-view.rso`](examples/rso-stpa-view.rso) | Textual train-door architecture with `// @stpa` annotations for the editor preview. |
| [`visual-code-extensions/`](visual-code-extensions/) | Two installable VSIX packages. Modeler 0.2.0 edits `.ttl` files in the notation and still supports `.rso` files with Turtle export. It includes a starter demonstrating subsystem delegation and a sampling transfer relation. |

## Major design decisions

1. **Start with the mathematical relation.** Following Mesarovic, a system model specifies a relation over a signature of coordinates. A terminal model partitions its coordinates into inputs and outputs, with a relation `S ⊆ X × Y`; it need not assign exactly one output per input. The model is information content, not the physical system or the abstract set itself.
2. **Keep design, realization, and evidence distinct.** BFO and CCO provide the ontological foundation. NASA’s performer–disposition–process pattern is optional grounding for a physical implementation. An architecture can be specified before anything is installed. A trace describes a process; it is not the process.
3. **Distinguish possible, observed, and prescribed behavior.** A predicted trace can be observed and still fail a criterion. Mesarovic’s `(G, T, R)` separates the performance measure, context-dependent reference, and satisfaction relation. A trace-level verdict is not a model-wide acceptance claim.
4. **Separate endpoints, contracts, and topology.** An endpoint belongs to a particular usage of a reusable component definition. Its interface contract describes permitted interactions. A connection joins at least two distinct endpoints in one architecture scope; sharing a bus does not imply that every participant exchanges with every other participant.
5. **Make exchanges explicit.** One exchange type separates **what is transferred** from **how it is transferred**. An `ExchangeParticipation` assigns a role per exchange, not permanently to the endpoint. The same endpoint can consume obstruction feedback and produce a reversal command.
6. **Respect subsystem boundaries.** Cross-subsystem connections use exposed boundary endpoints. Delegation only exposes an internal endpoint while preserving the relevant contract semantics. Encoding changes, buffering, or other transformations that affect those semantics belong in a separate behavior relation.
7. **Bind architecture to behavior explicitly.** For an exchange used in a composition, bind each participation to a coordinate of a declared operand relation. Declare exactly one transfer option for that use: an explicit identity assumption or a transfer relation. An architecture-only exchange can remain unbound. The Modeler starter uses a sampling relation rather than equating timestamped sensor events with controller Boolean samples.
8. **Add STPA as a view over the same architecture.** Assign control roles to existing usages and use existing exchange participations for control and feedback paths. Pair the controller’s estimate with a distinct modeled process-state coordinate without asserting equality. The STPA vocabulary ships in the architecture module but is optional: its shapes target only STPA instances, so architecture-only models need no STPA view. It covers the control-structure step, not a complete STPA analysis.
9. **Use different tools for different checks.** OWL defines meaning; SHACL checks the authored graph; a separate relational evaluator would compute behavior, check transfer compatibility and coverage, and evaluate goals. The repository does not include that evaluator. Editor diagnostics are not OWL reasoning or SHACL validation.

The architecture vocabulary is inspired by the Systems Attribute Ontology ([SAO](https://github.com/kmokos/requirements-ontology)), not an import of it. The textual notation borrows SysML v2’s definition-and-usage style, not its grammar or metamodel. See [References.md](References.md) for the sources and standards.

## Use the VS Code tools

### Install the VSIX packages

1. Clone the repository or use **Code → Download ZIP** on GitHub and extract the repository ZIP. Keep the `.vsix` files intact.
2. Open **Visual Studio Code desktop 1.85 or later**, not Visual Studio IDE. Open the Command Palette with `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS).
3. Run **Extensions: Install from VSIX…** and select `visual-code-extensions/RSO Model Editor.vsix`. It appears as **RSO Modeler** and replaces an installed 0.1.0.
4. To add visualization, run the same command again and select `visual-code-extensions/RSO STPA Preview.vsix`. This is a **separate companion**, not an update or replacement for Modeler. Reload VS Code if prompted.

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

### Preview the STPA control structure

1. Run **RSO STPA: Open Train-Door Example** to open the bundled model and preview together. Or open [`examples/rso-stpa-view.rso`](examples/rso-stpa-view.rso) and run **RSO STPA: Preview Control Structure**.
2. Look for the **reversal command** from controller to drive, **obstruction feedback** from sensor to controller, and separate cards for the controller’s estimate and the modeled doorway state.
3. For your own model, copy the example’s `// @stpa` annotations. Name an existing architecture with `view`, assign roles to existing component usages, and reference an exchange and its producer and consumer participation names for each path. Close the annotation block with `// @stpa end`. The preview updates as you edit.

The companion previews `.rso` and `.rfo` files; it does not register `.rfo` as a Modeler language. **STPA content does not round-trip between the two examples:** the STPA preview does not read Turtle, Modeler’s exporter ignores `// @stpa` comments, and Modeler’s Turtle view keeps STPA triples unchanged without showing them. Opening the `.ttl` example as a model shows its architecture in the notation and lists the STPA-only relations it keeps as Turtle. Use the `.ttl` example when you need formal STPA assertions and the `.rso` example when you want to see the editor preview.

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

The ontology and tools are drafts. The examples are hypothetical, not installed configurations, measured project data, rail requirements, or safety findings. The tools do not simulate the system, establish timing or safety, perform a complete STPA analysis, or import/export SysML. A successful export or SHACL check does not establish that a requirement is satisfied.

RSO and its VS Code tooling are proprietary and available free of charge under [LICENSE.md](LICENSE.md). Consult that file for the permitted uses and restrictions. Imported components retain their own licenses, listed in [Third-Party-Licenses.md](Third-Party-Licenses.md). For questions or bug reports, use the [repository issue tracker](https://github.com/fitzsystems/Relational-Systems-Ontology/issues).
