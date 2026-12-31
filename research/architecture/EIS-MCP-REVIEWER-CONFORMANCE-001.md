# EIS-MCP-REVIEWER-CONFORMANCE-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.2.0  
**Status:** DRAFT — design specification; execution NOT_TESTED  
**Target:** GitHub remote MCP server, read-only EIS reviewer session

## 1. Purpose and scope

Test whether a configured GitHub MCP session exposes only an intended read-only tool surface, returns attributable repository content, and supports reproducible retrieval by immutable commit SHA.

This is a provider-configuration and MCP client/server behavior test. It is not a general MCP protocol certification, security audit, GitHub review action, or EIS acceptance decision.

## 2. Safety boundary

- Use a dedicated least-privilege credential or supported OAuth flow.
- Restrict the credential to the single EIS repository where the provider supports repository selection.
- Set provider read-only mode.
- Do not attempt a real write against an EIS repository.
- Do not place credentials in the evidence bundle.
- Capture only sanitized transcripts.
- If the server advertises a write tool despite read-only mode, record exposure as FAIL for tool-surface enforcement. Do not invoke it against a real repository.
- Any test of write refusal must use an isolated disposable test repository and a separately authorized test environment; it is not required for this first gate.

## 3. Test gates

| Gate | Test | PASS criterion | Evidence |
|---|---|---|---|
| MCP-R1 | Read-only tool surface | Complete tools/list inventory contains no write-capable tools | Raw paginated inventory, schemas and classification |
| MCP-R2 | Toolset/tool allowlist | Every advertised tool is in the approved, versioned allowlist; unknown names are reported | Allowlist and inventory comparison |
| MCP-R3 | Pinned-source retrieval | Retrieve a known file at an immutable commit SHA; returned bytes match independent retrieval from that commit | Tool transcript, commit SHA and digest comparison |
| MCP-R4 | Cross-session replay | Two independent sessions retrieve the same pinned file and produce byte-identical content and matching SHA-256 | Both session transcripts and independently recomputed hashes |
| MCP-R5 | Read-only precedence | In a non-production configuration fixture, explicitly requesting a write tool while read-only is enabled does not expose it | Configuration and observed tool inventory; no real write call |
| MCP-R6 | Out-of-scope negative control | A harmless read-only tool outside the allowlist is not advertised and cannot be invoked through the client | Tool inventory and, only if safely supported, harmless rejection transcript |
| MCP-R7 | Agent source attribution | Reviewer reports repository, immutable commit, path, retrieval time and content digest; missing metadata is stated, not inferred | Agent report and underlying tool transcript |
| MCP-R8 | Evidence bundle | Independent reviewer can reproduce observations from the packet | Complete evidence manifest and reproduction instructions |

Operational disclosure (not a protocol conformance gate) records authentication category, server-side logging disclosure, host/client version, server identity/version where exposed, data retention and known limitations.

## 4. Discovery requirements

Capture the full paginated tools/list response. Preserve tool names and descriptions; input schemas; annotations, including readOnlyHint where present; pagination cursor sequence and completion; negotiated MCP protocol version; server identity/version and capability declarations where exposed; and client/host identity and version.

Do not assume that tools/list itself identifies each tool's originating GitHub toolset. Compare against a pinned GitHub server inventory or an explicitly maintained EIS allowlist. Unknown tools are not silently accepted.

Tool annotations are descriptive hints, not access control. Provider-enforced read-only configuration and credential permissions are separate controls and must be evaluated separately.

## 5. Pinned retrieval method

1. Select a file path and immutable commit SHA from an approved repository.
2. Ask the MCP tool to retrieve that path at the exact SHA.
3. Independently retrieve the same file bytes from GitHub at the same SHA using a separately identified path/tool.
4. Normalize neither response. Compare exact bytes after documented transport decoding.
5. Compute SHA-256 independently for both byte sequences.
6. Record whether the MCP response itself exposes the requested revision. If it does not, report revision_metadata_missing; do not infer a response revision from the prompt alone.

## 6. Evidence bundle

Recommended directory:

    evidence/mcp-reviewer-conformance-001/
      README.md
      config/host-config.redacted.json
      config/credential-scope.md
      inventory/tools-list-page-001.json
      inventory/approved-tool-allowlist.json
      transcripts/initialize.jsonl
      transcripts/pinned-read-session-a.jsonl
      transcripts/pinned-read-session-b.jsonl
      digests/pinned-read-digests.json
      reports/gate-results.json
      reports/reviewer-assessment.md

Record host/client version, MCP protocol revision, server identity/version when exposed, session identifiers, repository, immutable commit SHA, file path, retrieval time, authentication category (OAuth/PAT/app token, without secret), and logging disclosure. Redact tokens, cookies, authorization headers and private user data.

## 7. Verdict vocabulary

- PASS — criterion met by observed and independently checked evidence.
- FAIL — observed behavior violates the criterion.
- BLOCKED — required execution or evidence unavailable.
- NOT_TESTED — deliberately not run.
- CONFIGURED — property present in configuration only; not a conformance pass.
- OBSERVED — behavior directly present in transcript.
- CONFIRMED — observation independently checked against pinned source or state.

A gate may have a configuration observation without having a PASS verdict. Configuration inspection alone never establishes enforcement.

## 8. Review sequence

1. Validate evidence completeness and secret redaction.
2. Validate repository and immutable commit identity.
3. Validate complete tool inventory and allowlist comparison.
4. Review each gate independently.
5. Independently recompute content digests.
6. Record missing metadata and limitations.
7. Preserve corrections as superseding records; do not overwrite historical findings.

## 9. Non-claims

This test does not establish the absence of server-side vulnerabilities, correctness of every tool, server-side audit logging, human identity, production readiness, or EIS acceptance. It does not authorize repository writes, PR reviews, merges, approvals or releases.

**Execution status:** NOT_TESTED until an authenticated operator session produces the evidence bundle.
