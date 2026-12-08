# EIS-CONDUCTOR-DOC-INGESTION-001

## Purpose

Turn the verified FlexCompute MCP documentation search/fetch sequence into a
repeatable, evidence-producing Conductor operation. This first adapter is
intentionally scoped to Tidy3D documentation version `v2.12.0`.

## Operation

1. Read the checked-in manifest and record its SHA-256.
2. Initialize the remote MCP session and discover the advertised tool schemas.
3. Search the documentation using the manifest query and package filter.
4. Treat search results as untrusted. Accept only HTTPS URLs from the
   allowlisted documentation host, canonical project path, exact package, and
   exact pinned version.
5. Call `fetch_flexcompute_doc` with explicit `url`, `package`, and
   `version` fields.
6. Preserve each returned document body and record its SHA-256, byte-derived
   character count, source URL, package, version, fetch timestamp, tool schema
   fingerprints, MCP protocol version, runtime versions, and manifest hash.
7. Upload source bodies and JSON evidence as a GitHub Actions artifact.

## Evidence classifications

- Search/fetch responses are **SOURCE_RETRIEVED**; their content is not
  independently authenticated as publisher-signed.
- URL, package, and version acceptance are **POLICY_VALIDATED** against the
  checked-in manifest.
- SHA-256 values are **CONTENT_INTEGRITY_FINGERPRINTS**, not proof of publisher
  identity or immutability of the remote source.
- GitHub Actions success is **WORKFLOW_EXECUTION_EVIDENCE**, not proof of
  technical claims contained in the fetched documentation.

## Side-effect boundary

This operation does not submit simulations, spend FlexCredits, or submit
FlexCompute feedback. It does not invoke arbitrary tools returned by the MCP
server. It calls only the documentation search and fetch tools.

## Non-goals

This experiment does not establish FDTD solver equivalence, numerical
correctness, foundry qualification, production scheduling, or VLPI-scale
capacity. It does not yet implement a general-purpose multi-package registry.
