# EIS-CONDUCTOR-POLICY-PROFILE-001

**Version:** 0.1.0  
**Status:** DRAFT — parameterized policy contract; not frozen  
**Owner:** Earth ICT, SPC (EIS)

## 1. Purpose

Define how an independently operated CONDUCTOR declares, evaluates, and records local security and geopolitical policy without hard-coding one operator's technology choices into the federation protocol.

**EIS position: standardize required security properties and policy interfaces; parameterize approved mechanisms and operator-specific policy values.**

A parameter is not a security waiver. Mandatory invariants remain mandatory even when the implementation mechanism is configurable.

## 2. Policy layers

Every deployment MUST distinguish:
1. **Invariant:** a required property that cannot be disabled by a profile parameter.
2. **Mechanism:** a selectable implementation that provides an invariant (for example, an approved transport-security suite or key-management service).
3. **Local policy value:** an operator-selected value, scope, threshold, or allow/deny rule.
4. **Evidence:** the actual effective configuration, version, enforcement result, and provenance for a particular job or delegation.

Policy is evaluated at the sending and receiving CONDUCTORs. The receiving operator retains final authority to accept, reject, or require human review.

## 3. Security invariants

A conforming implementation MUST provide, using locally approved mechanisms:
- authenticated peer identity before accepting a trusted federation request;
- authorization bound to peer, purpose, workload, capability, manifest digest, and validity period;
- confidentiality and integrity protection for sensitive data in transit;
- encryption or an explicitly approved equivalent protection for sensitive data at rest;
- integrity-protected artifacts and signed evidence envelopes;
- replay resistance, expiry, revocation, and auditable key lifecycle;
- least-privilege access, separation of duties, and tenant/workload isolation;
- fail-closed behavior when required identity, policy, key, or trust evidence is unavailable;
- no export or remote execution when local policy denies it.

These are architectural requirements, not a claim that any implementation has been security-certified.

## 4. Parameter families

The following are policy-profile inputs. Values are selected by the operator and versioned with the deployment policy.

### 4.1 Cryptography and encryption

- transport_security_profile: locally approved secure transport profile and version.
- transport_cipher_suites: allowlist of negotiated suites; no universal suite is prescribed here.
- data_at_rest_profile: approved storage encryption mechanism and configuration.
- key_management_mode: local KMS, HSM, cloud KMS, hardware-backed keys, or another approved custody model.
- key_custody_boundary: organization, jurisdiction, provider, or dedicated security domain responsible for key custody.
- key_rotation_policy: rotation interval, event triggers, and emergency rotation procedure.
- key_revocation_policy: revocation propagation and behavior for active jobs, cached artifacts, and peer trust.
- signing_profile: approved algorithm, key type, signature format, and trust-root lifecycle for manifests and evidence.
- crypto_agility_policy: how algorithms and profiles are versioned, deprecated, replaced, and tested.
- post_quantum_migration_profile: operator's readiness/transition policy; not a universal algorithm mandate in this specification.

Sensitive workloads MUST NOT silently downgrade to plaintext or an unapproved profile. If no mutually acceptable profile exists, the delegation is rejected or held for explicit human review.

### 4.2 Identity and trust

- identity provider and federation trust roots;
- peer enrollment and proof-of-possession requirements;
- credential lifetime, renewal, revocation, and emergency disablement;
- service identity and workload identity mechanisms;
- allowed trust domains and cross-domain approval rules.

### 4.3 Jurisdiction and data governance

- allowed execution jurisdictions and regions;
- data-residency and data-transfer rules;
- data classification and permitted processing locations;
- export-control, sanctions, and restricted-party review hooks where applicable;
- retention, deletion, legal hold, and audit access rules;
- permitted subprocessors and cloud providers;
- rules for remote access and support personnel.

The profile records the operator's policy decision and its policy-source references. It does not decide what law applies or substitute for legal advice.

### 4.4 Workload and resource governance

- permitted workload classes and tool capabilities;
- CPU, memory, accelerator, storage, network, and worker quotas;
- wall-time, monetary budget, FlexCredit/paid-compute ceiling, and energy budget;
- human approval thresholds and emergency-stop policy;
- data egress and artifact-return rules.

### 4.5 Evidence and interoperability

- accepted manifest, policy, and evidence schema versions;
- required signature and provenance checks;
- allowed tool/runtime versions;
- required evidence classes and unknown-field handling;
- peer conformance level and local acceptance rules.

## 5. Policy evaluation

For each proposed local or federated operation, the policy engine returns one of:

- ALLOW: all required checks pass for the exact operation and manifest digest;
- DENY: a policy requirement fails;
- REVIEW: a human decision or missing policy interpretation is required.

The decision record MUST bind:
- requesting and receiving CONDUCTOR identities;
- operation and immutable input/manifest digest;
- workload class, data classification, and requested capabilities;
- effective policy-profile identifier and version;
- selected cryptographic and key-management profiles;
- relevant jurisdiction and execution-location decision;
- budget and approval references;
- decision, reason codes, timestamp, expiry, and policy-engine version.

A policy change does not retroactively rewrite the decision record for an earlier job. New work is evaluated against the then-effective policy.

## 6. Negotiation rules

- The sender declares required properties and permitted mechanism profiles; it does not dictate the receiver's local policy.
- The receiver independently selects an allowed profile from the mutually compatible set.
- Unknown mandatory fields, unsupported schema versions, missing security properties, and unacceptable downgrade attempts are rejected or held for review.
- The negotiated profile and effective configuration are recorded in the job's provenance.
- Negotiation MUST NOT reveal secrets, private keys, credentials, or internal policy details beyond the minimum decision result needed by the peer.

## 7. Illustrative configuration (not an approved production profile)

    policy_profile:
      id: eis-example-policy
      version: 0.1.0
      status: illustrative-only
      federation:
        peer_enrollment: operator_managed
        unknown_peer: deny
        unknown_schema: deny
        remote_execution: require_local_approval
      cryptography:
        transport_security_profile: operator_defined
        transport_cipher_suites: operator_allowlist
        data_at_rest_profile: operator_defined
        key_management_mode: operator_defined
        key_custody_boundary: operator_defined
        key_rotation_policy: operator_defined
        key_revocation_policy: operator_defined
        signing_profile: operator_defined
        crypto_agility_policy: versioned
        post_quantum_migration_profile: operator_defined
      jurisdiction:
        allowed_execution_locations: operator_defined
        data_residency_rules: operator_defined
        transfer_rules: operator_defined
        export_control_review: operator_defined
      governance:
        human_approval_thresholds: operator_defined
        budget_ceiling: operator_defined
        data_egress: deny_by_default
      enforcement:
        missing_required_security_property: deny
        incompatible_crypto_profiles: deny_or_review
        policy_decision_record: required

This example deliberately does not select a cipher, cryptographic library, KMS, HSM, cloud, identity provider, country, or legal regime. A real deployment must replace every operator_defined value with an approved, testable configuration before accepting sensitive work.

## 8. Conformance tests

A future policy-profile conformance suite MUST test:
1. secure transport required for sensitive federation traffic;
2. no silent plaintext or weaker-profile downgrade;
3. sender/receiver profile negotiation and incompatibility rejection;
4. key rotation and revocation, including active-job behavior;
5. signed manifest and result-envelope verification;
6. replay, expiry, and stale-credential rejection;
7. data-at-rest protection and key-custody boundary recording;
8. jurisdiction, data residency, and transfer-policy deny/review paths;
9. policy-version binding to job and evidence records;
10. missing or unknown mandatory policy fields fail closed;
11. audit records contain effective profile IDs but no secrets;
12. operator-specific profiles can differ while sharing the same conformance contract.

Tests should use synthetic keys, identities, manifests, and data. No production secrets or proprietary PDK material belong in public fixtures.

## 9. FlexCompute and community channels

EIS should treat external technical communities as complementary channels, not as the CONDUCTOR control plane:

- [Tidy3D Community Library](https://www.flexcompute.com/tidy3d/learning-center/community-library): public, curated notebooks and reproducible examples; appropriate for sanitized, shareable educational or technical examples.
- [Tidy3D GitHub Issues](https://github.com/flexcompute/tidy3d/issues): bugs and actionable client-library defects.
- [Tidy3D GitHub Discussions](https://github.com/flexcompute/tidy3d/discussions): questions, design feedback, ideas, and community exchange.
- [FlexCompute Technical Support](https://www.flexcompute.com/tidy3d/technical-support/): account-specific, confidential, or vendor-support matters; use the vendor's current support process.
- EIS GitHub: canonical EIS requirements, issue tracking, contracts, reproducible test cases, design decisions, and CI evidence.

Before submitting to a public community, remove credentials, account identifiers, private PDK/foundry material, proprietary layouts, unpublished IP, customer data, and confidential simulation inputs. The Community Library's posted terms state that creators retain ownership but grant Flexcompute a non-exclusive, royalty-free, worldwide license to publish, distribute, and promote submissions; submissions may be publicly accessible and are not confidential. Review the current terms and obtain all co-author and collaborator permissions before submitting. A public notebook submission is not a confidential support request.

## 10. Evidence boundary

This document defines a draft policy interface. It does not select or certify cryptographic algorithms, establish legal compliance, implement a policy engine, deploy federation, or authorize transfer of any data. All profiles remain operator-controlled and subject to review.