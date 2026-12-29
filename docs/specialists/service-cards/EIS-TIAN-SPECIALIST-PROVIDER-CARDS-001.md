# EIS-TIAN-SPECIALIST-PROVIDER-CARDS-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — four provider-specific service registration cards  
**Common role:** `eis.specialist.tian`

## 1. Purpose

Provide interchangeable provider-specific service cards for Claude, Grok, Kimi and Gemini. All four implement the same EIS Tian-specialist role, task contract, evidence rules and authority boundary. Provider/model choice is an execution backend, not a change to the physics contract.

**Important:** provider documentation establishes that an integration path exists; it does not establish that an EIS Tian-specialist service is deployed, that its tools are connected, or that a model is competent/qualified.

## 2. Card register

| Provider | Service ID | Integration path | EIS status |
|---|---|---|---|
| Claude / Anthropic | `eis.specialist.tian.claude` | Claude Code MCP client and/or Messages API MCP connector | PROVIDER PATH DOCUMENTED; EIS SERVICE NOT TESTED |
| Grok / xAI | `eis.specialist.tian.grok` | Grok Build MCP client and/or xAI API remote MCP tools | PROVIDER PATH DOCUMENTED; EIS SERVICE NOT TESTED |
| Kimi / Moonshot AI | `eis.specialist.tian.kimi` | Kimi Hosted Agents API remote Streamable HTTP MCP | PROVIDER PATH DOCUMENTED; EIS SERVICE NOT TESTED |
| Gemini / Google | `eis.specialist.tian.gemini` | Gemini Managed Agents / Interactions API remote MCP; Gemini CLI client alternative | PROVIDER PATH DOCUMENTED; EIS SERVICE NOT TESTED |

## 3. Provider documentation

- Claude: https://platform.claude.com/docs/en/agents-and-tools/mcp-connector
- Grok: https://docs.grok.com/developers/tools/remote-mcp
- Kimi: https://www.kimi.ai/resources/mcp-client
- Gemini: https://blog.google/innovation-and-ai/technology/developers-tools/expanding-managed-agents-gemini-api/

These are provider integration references, not EIS endpoint configuration. The specific host, model, account, adapter, credentials and deployment environment must be selected and tested separately.

## 4. Shared service contract

Every provider card uses the same:
- Role definition: `docs/specialists/EIS-TIAN-SPECIALIST-001.md`
- First assignment: `docs/specialists/assignments/EIS-TIAN-PHYSICS-TRANSCRIPTION-001.md`
- Physical/algorithmic boundary: `docs/architecture/EIS-KKA-OPERATOR-BOUNDARY-001.md`
- Capability schema: `schema/service/eis-specialist-capability-profile.schema.json`

Required EIS adapter operations: `describe_capabilities`, `submit_task`, `get_task_status`, `get_task_result`, `cancel_task`, `get_artifact`. No operation is presumed available until exercised.

## 5. Conformance sequence

1. Register exact model ID/version, adapter build, provider account/region and MCP protocol revision.
2. Connect to a deployed EIS Tian-specialist endpoint using read-only, least-privilege access.
3. Capture `tools/list` and any resources/prompts actually exposed.
4. Verify read-only enforcement and ensure no write-side-effect tools are exposed for qualification.
5. Submit a synthetic health/echo fixture before the Tian physics assignment.
6. Run `EIS-TIAN-PHYSICS-TRANSCRIPTION-001` on the pinned source packet.
7. Preserve raw provider output, tool transcript, source refs, artifact hashes and Conductor verification.
8. Run blind independent reproduction using a different provider/service or qualified human examiner.
9. Keep each provider's result separate; compare disagreements rather than blending answers.
10. Human governance decides whether any service advances a qualification gate.

## 6. Qualification status semantics

- `AVAILABLE_NOT_TESTED`: public provider documentation describes an MCP integration path.
- `UNKNOWN`: EIS endpoint, adapter, tools, operations, task lifecycle and artifact custody have not been tested.
- `DEMONSTRATED`: may be assigned only after an attributable EIS conformance execution passes.
- `NOT_AVAILABLE`: use only after a capability is actually checked and found unavailable.

No provider is qualified by this card set. No model/provider is assumed better than another. Conductor owns task identity, dispatch, evidence custody and verdict; the specialist is a producer; the independent examiner challenges the result; human governance controls advancement.

## 7. Security

- Never commit provider API keys, OAuth tokens, cookies, personal access tokens or secrets.
- Use provider-managed secret storage or environment injection.
- Start with public source packet and read-only EIS repository access.
- No repository writes, PR mutations, merge, deployment, billing or external side effects during first qualification.


## 8. One shared read-only service binding

All four cards are now bound to the same logical service and endpoint identity:

- Service: `eis.service.tian.readonly`
- Endpoint ID: `EIS-TIAN-READONLY-MCP-ENDPOINT-001`
- Contract: `docs/architecture/EIS-TIAN-READONLY-MCP-SERVICE-001.md`
- Machine-readable inventory: `examples/mcp/eis-tian-readonly-mcp-tool-inventory.example.json`

The endpoint is **NOT_DEPLOYED**; no URL, TLS identity or provider connection is claimed. The common tool surface contains six read-only research-context tools. Provider outputs remain separate and are returned to Conductor outside this read-only service. All four cards must pass the same inventory, assignment-digest, source-manifest-digest and read-only enforcement tests before dispatch.

The source packet remains `PARTIAL_METADATA_ONLY_BYTES_NOT_ACQUIRED`; therefore the first Tian physics assignment remains blocked. Shared endpoint identity does not bypass source custody.
