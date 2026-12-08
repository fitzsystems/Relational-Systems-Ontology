# RSO Third-Party Notices

This inventory covers the RSO core, architecture extension, STPA control-structure view, and train-door example. It identifies the licenses of imported ontology artifacts, not the license of RSO itself. The current RSO ontology drafts do not declare their own license.

## Imported ontology dependencies

| Dependency | SPDX identifier | How RSO uses it | What to retain when redistributing it |
| --- | --- | --- | --- |
| Basic Formal Ontology (BFO) 2020 | `CC-BY-4.0` | The RSO core directly imports the BFO 2020 `bfo-core.ttl` artifact. | Give attribution, include the license link, and indicate any changes. This license applies to the ontology artifact, not to the ISO/IEC publication as a whole. |
| Common Core Ontologies (CCO) 2.2 | `BSD-3-Clause` | The RSO core directly imports the Information Entity Ontology and Artifact Ontology. The CCO import chain also brings in the Geospatial Ontology and Time Ontology. | Retain the copyright notice, license conditions, and disclaimer. Do not use the copyright holder’s or contributors’ names to endorse derived products without permission. |

- **BFO:** [BFO 2020 distribution](https://github.com/BFO-ontology/BFO-2020) · [CC BY 4.0 license text](https://creativecommons.org/licenses/by/4.0/legalcode).
- **CCO:** [Common Core Ontologies repository](https://github.com/CommonCoreOntology/CommonCoreOntologies) · [BSD 3-Clause license and CUBRC copyright notice](https://github.com/CommonCoreOntology/CommonCoreOntologies?tab=BSD-3-Clause-1-ov-file).

## References and tools that are not imported dependencies

- The Systems Attribute Ontology (SAO) is a design reference. Its public upstream repository is GPL-3.0-licensed, but the RSO architecture extension imports RSO Core, not SAO.
- The NASA report, SysML v2 specification, and STPA Handbook inform the design but are not imported or bundled. See [REFERENCES.md](REFERENCES.md).
- The separate RSO Modeler VS Code extension uses the VS Code host API and declares no runtime npm dependencies.

For a release, keep these notices separate from the `LICENSE` file that states RSO’s own terms. If distributing copies of dependency artifacts, include their applicable notices and license materials.
