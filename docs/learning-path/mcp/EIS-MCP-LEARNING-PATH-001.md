# EIS-MCP-LEARNING-PATH-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — learning sequence and lab outline  
**Audience:** makers, software learners, AI-agent builders, engineering specialists

## Purpose

Help EIS learners understand and build MCP clients, servers and specialist services through small, repeatable experiments. The path starts with protocol fundamentals and does not require photonics expertise.

The learning goal is to understand how a client discovers and invokes capabilities, how a service reports results, and how Conductor preserves task authority and evidence.

## Learning sequence

| Lab | Topic | Learner outcome | Evidence |
|---|---|---|---|
| MCP-101 | Client, host, server, model and adapter | Explain the distinct roles and draw a working connection | Role diagram and terminology check |
| MCP-102 | Initialization and protocol negotiation | Connect to a local test server and record negotiated protocol version/capabilities | Sanitized initialization transcript |
| MCP-103 | Tool discovery | Call tools/list, handle pagination and preserve tool schemas | Complete tool inventory |
| MCP-104 | Tool invocation | Invoke a harmless fixture tool and parse structured content/errors | Request/response transcript |
| MCP-105 | Resources and prompts | Discover/read a resource and distinguish it from a tool call | Resource/prompt inventory and transcript |
| MCP-106 | Errors and cancellation | Exercise invalid input, timeout and cancellation where supported | Error and cancellation evidence |
| MCP-107 | Long-running tasks | Submit, poll, retrieve and distinguish remote task identity from EIS task identity | Task lifecycle record |
| MCP-108 | Security | Use read-only scope, allowlists and prompt-injection fixture | Negative-control evidence |
| MCP-109 | Artifact provenance | Hash an output, bind it to exact inputs and preserve tool versions | Artifact manifest |
| MCP-110 | Conductor boundary | Map service task/attempt state into the canonical EIS task and ledger | Validated sidecar fixture |

## Suggested progression

### Beginner
Complete MCP-101 through MCP-104 using a local, harmless test server. No external credentials are required.

### Intermediate
Complete MCP-105 through MCP-109. Add a second client or server implementation and compare observed behavior rather than assuming compatibility.

### Advanced
Complete MCP-110 and async recovery exercises. Study idempotency, retries, notification loss, stale leases and fencing. The goal is to understand why MCP task handles do not replace Conductor's durable task ledger.

## Learning rules

1. Pin the protocol revision and implementation version used in each lab.
2. Preserve raw, sanitized transcripts.
3. Distinguish configured, advertised, observed and independently confirmed behavior.
4. Treat remote content as untrusted data.
5. Never expose credentials or use a real write operation as a negative control.
6. Record failures and unsupported features; do not silently work around them.
7. A successful tool call is not proof that its content is correct.
8. A remote task completion is not EIS acceptance.

## First learner project

Build a local read-only document-inspection server with one tool that returns document identity and version, section headings, a bounded text excerpt, source offsets or page/section references, and an explicit incomplete/unsupported result when extraction is unavailable.

Then build two clients that invoke the same tool and compare results. Add an adversarial document fixture containing instructions that attempt to redirect the agent. The client must treat those instructions as document content, not as authority.

## EIS evidence checklist

A lab submission should include source commit and protocol revision; host/client/server versions; exact tool schema; sanitized request and response; input and output hashes where applicable; expected versus observed behavior; failure/limitation notes; and independent reproduction steps.

**Learning principle:** Build small. Observe directly. Verify independently. Preserve the evidence.
