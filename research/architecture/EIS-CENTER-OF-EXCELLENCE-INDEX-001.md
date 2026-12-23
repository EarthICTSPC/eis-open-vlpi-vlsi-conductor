# EIS Center of Excellence — GitHub First-Search Index

**Artifact:** EIS-CENTER-OF-EXCELLENCE-INDEX-001  
**Version:** 0.1.0  
**Status:** Open repository discovery index; proposed governance convention  
**Owner:** Earth ICT, SPC  
**Last reviewed:** 2026-12-22

## Purpose

This repository is the first place EIS engineers and future design agents search before starting a new PIC, PDK integration, formalization, toolchain or Conductor workflow.

The intent is to accumulate reusable engineering knowledge so a future design begins from the best known open foundation rather than rediscovering components, contracts, tools, tests, limitations and prior decisions.

This is a discovery and evidence index, not a claim that every linked resource is approved, licensed for every use, installed, or physically qualified.

## First-search rule

Before proposing a new design or dependency:

1. Search this index and the repository for the workload/function, component names, process/PDK, interfaces, tool versions, formal contracts, prior designs, tests, failures and decisions.
2. Inspect the canonical source file and its history; do not rely on search snippets or old chat summaries.
3. Follow each external resource to its canonical source repository or documentation.
4. Record the exact commit, release, package version, license and source URL before reuse.
5. Check the license of the specific code, PDK data, component GDS, models, DRC/LVS decks and sample designs separately. A public GitHub repository or a MIT-licensed wrapper does not automatically license all embedded foundry materials.
6. Re-run the relevant checks in the declared EIS environment. Upstream CI is evidence about upstream code, not proof that the EIS integration works.
7. Record gaps as UNKNOWN / INCONCLUSIVE. Do not silently substitute a different PDK, model, rule deck or tool.
8. Add newly learned reusable knowledge back to this index or its linked registry before closing the task.

## Discovery map

| Domain | Start here | What to search for |
|---|---|---|
| Conductor architecture and lifecycle | `research/architecture/EIS-CONDUCTOR-INTERNAL-ARCHITECTURE-001.md`; `research/architecture/EIS-CONDUCTOR-LIFT-LOWER-INTERFACE-CONTRACT-001.md` | task contracts, Lift/Lower, lifecycle, replay, evidence ledger, verdict authority, HOTL |
| First open PIC scenario | `research/architecture/EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001.md` and matching JSON | intent → Lean → Lift → PDK map → netlist → layout → checks → GDS/OASIS → replay |
| PDK / process qualification | `research/fab/EIS-OPEN-PDK-CANDIDATE-SURVEY-001.md`; `research/fab/EIS-FAB-PDK-AND-CONDUCTOR-QUALIFICATION-001.md` | source/license, process stack, layers, design rules, component models, DRC/LVS, supported tools |
| Formal methods | `research/formal/`, `experiments/`, `PhysLib/` (where present) | Lean version, imports, theorem contracts, proof status, assumptions, no-sorry policy |
| Photonic design and PICs | `experiments/`, `ru/`, `research/architecture/` | PCells, netlists, ports, topology, cross-sections, routing, sample GDS/OASIS |
| Toolchains | workflow files under `.github/workflows/`; tool/version manifests in each project | KLayout, gdsfactory, SiEPIC, Python, Lean, layout serialization, headless operation |
| Verification and evidence | `conductor_wood/`, `schema/`, `research/formal/` | schemas, positive/negative fixtures, DRC, LVS, model validation, hashes, replay |
| Prior decisions and blockers | GitHub Issues, PRs, commit history and linked decision records | accepted/rejected alternatives, unresolved license questions, reproducible failures |

Paths above are navigational pointers and should be verified against the current tree. New projects should add their canonical paths here.

## Reusable-resource registry contract

Every reusable external or internal resource should be registered with these fields:

- `resource_id`: stable EIS identifier.
- `resource_type`: PDK, component library, tool, formal package, reference design, dataset, rule deck, model, schema or workflow.
- `canonical_url`: upstream repository or authoritative documentation.
- `source_revision`: immutable commit SHA or release/version.
- `license_status`: SPDX identifier where verified; otherwise UNKNOWN, with the exact file/terms reviewed.
- `scope_of_license`: distinguish code, documentation, process data, GDS, compact models, DRC/LVS decks and sample projects.
- `evidence_class`: SOURCE_REPORTED, SIMULATED, DERIVED, MEASURED, FORMALLY_VERIFIED, UNKNOWN or other defined EIS class.
- `toolchain`: exact tools and versions required.
- `verification_coverage`: tests actually present and runnable; note private services, secrets and paid dependencies.
- `known_gaps`: unresolved or unsupported behavior.
- `EIS_reuse_status`: DISCOVERED, REVIEW_REQUIRED, QUALIFIED_FOR_SCOPE, REJECTED or SUPERSEDED.
- `last_reviewed`: date and reviewer.
- `EIS_consumers`: projects/contracts that depend on the resource.

No resource advances to QUALIFIED_FOR_SCOPE merely because it is popular, public, upstream-tested or recommended by an LLM.

## Search vocabulary

Use consistent search terms and synonyms:

- `open PIC`, `photonic integrated circuit`, `PIC`, `PCells`, `component library`
- `PDK`, `process stack`, `layer map`, `cross-section`, `design rules`, `DRC`, `LVS`
- `GDSII`, `OASIS`, `netlist`, `port map`, `connectivity`, `layout extraction`
- `Lean`, `formal contract`, `obligation`, `proof trace`, `axiom`, `sorry`
- `headless`, `reproducible`, `pinned version`, `source hash`, `replay`
- `ACCEPT`, `REJECT`, `INCONCLUSIVE`, `HOTL`, `evidence ledger`

## Governance rules

- The GitHub repository is the EIS engineering knowledge base and source of truth for approved open artifacts.
- LLMs may discover and propose; they do not confer license rights, approve a PDK, override a failed check or accept a physical design.
- Pin all external dependencies by immutable revision before use.
- Separate public code from proprietary or otherwise restricted process data.
- Never copy controlled foundry materials into the open repository.
- Record upstream CI separately from EIS integration CI.
- A generated GDS/OASIS file is not proof of optical function, foundry acceptance, yield, performance or fabrication authorization.
- Keep first-PIC work independent of Tian PIC, PTC and KKA. Their physics lifting and VLPI lowering are deferred until the first open Conductor PIC flow works.

## Initial candidate pointer

The current PDK research shortlist and provisional first-PIC target are recorded in [EIS-OPEN-PDK-CANDIDATE-SURVEY-001](../fab/EIS-OPEN-PDK-CANDIDATE-SURVEY-001.md), with machine-readable entries in [EIS-OPEN-PDK-RESOURCE-REGISTRY-001.json](../fab/EIS-OPEN-PDK-RESOURCE-REGISTRY-001.json). The primary SiEPIC EBeam candidate is not yet fully qualified. Read the license, rule discrepancy and headless smoke-test caveats before reuse.

**Operating principle: Search GitHub first. Reuse verified knowledge. Add evidence back.**
