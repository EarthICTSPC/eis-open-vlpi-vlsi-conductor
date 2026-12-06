# EIS-CONDUCTOR-FEDERATION-001

**Version:** 0.1.0  
**Status:** DRAFT — architecture note for review; not frozen  
**Owner:** Earth ICT, SPC (EIS)

## 1. Purpose

Define a federation model for independently operated CONDUCTOR instances across organizational, geographic, and geopolitical boundaries. EIS does not assume one global CONDUCTOR service, one hosting jurisdiction, one operator, or one trust domain.

A university, commercial organization, national laboratory, foundry ecosystem, or in-house VLPI–VLSI team may operate its own CONDUCTOR. Instances may cooperate when policy permits, while retaining independent control of their infrastructure, data, workers, credentials, budgets, and approvals.

## 2. Bedrock principle

**Federate the protocol and evidence conventions; do not centralize sovereignty.**

A federation is a network of autonomous CONDUCTORs, not a single distributed super-scheduler. Each participating instance is authoritative for its own jobs, resources, policy decisions, and execution evidence.

No peer may silently override another peer's policy or compel it to accept work.

## 3. Local authority and policy

Each CONDUCTOR MUST enforce its own applicable:
- jurisdictional and data-residency rules;
- export-control, sanctions, and restricted-party screening obligations where applicable;
- organizational security, privacy, IP, and confidentiality policies;
- foundry/PDK license and contractual restrictions;
- worker placement, network-egress, retention, and artifact-transfer policies;
- budget, energy, capacity, and human-approval gates.

The federation protocol does not determine the law or replace legal/compliance review. A local policy engine makes the allow, deny, or require-human-review decision for each proposed action.

## 4. Peer-to-peer cooperation

A CONDUCTOR may establish a relationship with another instance through an explicit, revocable trust configuration. At minimum, a peer relationship identifies:
- peer instance identity and operator;
- permitted purposes and workload classes;
- accepted manifest and evidence-schema versions;
- authentication and signing trust roots;
- allowed data classifications and transfer directions;
- permitted tool capabilities and resource offers;
- expiry, revocation, audit, and incident contacts.

Discovery does not imply trust. A valid identity does not imply authorization. An MCP endpoint does not imply either.

## 5. Job delegation and data boundaries

A cross-CONDUCTOR delegation MUST be an explicit, signed request bound to:
- immutable job/manifest digest;
- requesting and receiving instance identities;
- purpose, workload class, and requested capabilities;
- data classification and approved input references;
- budget/credit authority and maximum spend;
- geographic or organizational execution constraints;
- expiry, cancellation, and evidence-return requirements.

The receiving CONDUCTOR independently evaluates the request under its own policy before accepting it.

Prefer computation near sensitive data. Transfer the minimum necessary inputs and outputs. Where policy requires, send a job to the data rather than exporting the data. No automatic replication of private PDKs, source, layouts, model weights, credentials, or artifacts is permitted.

## 6. Execution and evidence

The receiving CONDUCTOR owns execution and worker isolation within its boundary. It returns a signed result envelope containing the accepted manifest digest, execution identity, tool/runtime versions, artifact digests, timestamps, evidence classes, and explicit unknowns or failures.

A remote result is evidence from that peer, not an automatic qualification. The requesting CONDUCTOR verifies signatures, provenance, schema compatibility, and local acceptance policy before using it. Tool success cannot imply DRC/LVS, simulation, foundry, or physical qualification.

## 7. MCP's role

MCP may expose typed tools and job-submission interfaces between instances. It is a transport/tool protocol boundary only. It is not:
- a global identity provider;
- a federation trust authority;
- a policy or legal-compliance engine;
- a durable cross-site job ledger;
- an authorization or budget authority;
- proof that data transfer or remote execution is permitted.

Authentication, authorization, signing, policy evaluation, durable state, and audit must be supplied by the CONDUCTOR deployment and its approved infrastructure.

## 8. Deployment profiles

- **EDU:** institution-operated instances with local identity, teaching-data controls, modest shared resources, and educational collaboration.
- **COM:** organization-operated instances with proprietary IP boundaries, contractual controls, dedicated worker pools, and local approval.
- **NATIONAL / RESEARCH:** institutionally or government-operated instances with jurisdiction-specific security, data-residency, and access requirements.
- **IN-HOUSE MASSIVE CO-DESIGN:** isolated, organization-controlled execution for large VLPI–VLSI campaigns; external collaboration is opt-in and partitioned by explicit interface and data contracts.
- **GLOBAL CO-OPERATION:** multiple autonomous peers contribute bounded work packages, public or explicitly shareable interfaces, and independently verifiable evidence.

These are deployment profiles, not a hierarchy. No profile is presumed universally suitable.

## 9. GitHub's role

GitHub can catalyze adoption by hosting open specifications, reference code, schema definitions, synthetic fixtures, formal models, conformance tests, and reproducible CI evidence.

GitHub is not required to be the runtime control plane, job ledger, artifact store, identity provider, or sole federation hub. A conforming CONDUCTOR should be deployable independently of GitHub and should be able to interoperate through documented interfaces.

## 10. Initial conformance obligations

A future federation conformance suite should test:
1. independent local policy decisions;
2. explicit peer trust and revocation;
3. signed, digest-bound delegation manifests;
4. receiver-side authorization and budget checks;
5. data-classification and transfer-direction enforcement;
6. execution locality and worker isolation;
7. signed result envelopes and artifact provenance;
8. cancellation, expiry, replay resistance, and audit;
9. rejection of unknown schema versions and unauthorized capabilities;
10. failure isolation when a peer is unavailable or untrusted.

## 11. Policy profile and cryptographic agility

The companion `EIS-CONDUCTOR-POLICY-PROFILE-001` defines the operator-controlled policy interface. EIS standardizes mandatory security properties and conformance tests while parameterizing approved mechanisms and local values, including transport security, encryption at rest, key custody, rotation, revocation, signing, crypto agility, and post-quantum migration planning.

A parameter is not a security waiver. Sensitive traffic must not silently downgrade to plaintext or an unapproved profile. Each receiver independently evaluates local policy; incompatible profiles are denied or held for human review. The effective profile and version are recorded with the job evidence.

## 12. Open decisions

- federation identity and trust-root format;
- manifest and signed result-envelope schemas;
- policy expression and interoperability format;
- secure transport and key lifecycle;
- peer discovery and registry model;
- delegation, cancellation, and retry semantics;
- cross-site artifact references and encryption;
- conformance levels and independent test fixtures.

No specific identity standard, cloud provider, legal regime, or cryptographic suite is selected by this draft.

## 13. Evidence boundary

This is an architectural draft, not a deployed federation, security certification, legal determination, or proof of regulatory compliance. It adds no remote endpoint, credential, paid service, or foundry data access.
