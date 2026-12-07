import { writeFile } from "node:fs/promises";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";

const target = process.argv[2] ?? "http://127.0.0.1:8000/mcp";
const client = new Client(
  { name: "eis-conductor-interface-test", version: "0.1.0" },
  { capabilities: {} },
);
const transport = new StreamableHTTPClientTransport(new URL(target));

function data(result: any): any {
  if (result.isError) throw new Error("MCP tool returned isError=true");
  if (result.structuredContent) return result.structuredContent;
  const textItem = result.content?.find((item: any) => item.type === "text");
  if (!textItem) throw new Error("MCP tool returned no structured or text content");
  return JSON.parse(textItem.text);
}

try {
  await client.connect(transport);
  const listed = await client.listTools();
  const required = [
    "get_capabilities", "submit_workload", "inspect_job", "cancel_job", "retrieve_evidence",
  ];
  const names = listed.tools.map((tool) => tool.name);
  for (const name of required) {
    if (!names.includes(name)) throw new Error(`missing required MCP tool: ${name}`);
  }

  const caps = data(await client.callTool({ name: "get_capabilities", arguments: {} }));
  if (caps.execution_enabled !== false || caps.durability !== false) {
    throw new Error("capabilities failed to disclose disabled execution/durability");
  }

  const digest = "sha256:" + "b".repeat(64);

  // Exercise concurrent requests through the real MCP Streamable HTTP server.
  const parallel = await Promise.all([1, 2].map((index) =>
    client.callTool({
      name: "submit_workload",
      arguments: {
        manifest_digest: digest,
        workload_class: "validation",
        idempotency_key: `parallel-ci-${index}`,
      },
    }),
  ));
  const parallelJobs = parallel.map(data);
  if (parallelJobs.some((job) => job.status !== "QUEUED" || job.execution_performed !== false)) {
    throw new Error("concurrent submissions did not produce inert queued receipts");
  }
  if (new Set(parallelJobs.map((job) => job.job_id)).size !== 2) {
    throw new Error("concurrent submissions did not receive distinct job identifiers");
  }
  for (const job of parallelJobs) {
    data(await client.callTool({
      name: "cancel_job",
      arguments: { job_id: job.job_id, reason: "concurrent CI test complete" },
    }));
  }

  const submitted = data(await client.callTool({
    name: "submit_workload",
    arguments: { manifest_digest: digest, workload_class: "validation", idempotency_key: "ci-smoke-001" },
  }));
  if (submitted.status !== "QUEUED" || submitted.execution_performed !== false) {
    throw new Error("submission did not produce an inert QUEUED receipt");
  }

  const inspected = data(await client.callTool({
    name: "inspect_job", arguments: { job_id: submitted.job_id },
  }));
  if (inspected.job_id !== submitted.job_id) throw new Error("inspect_job returned a different job");

  const receipt = data(await client.callTool({
    name: "retrieve_evidence", arguments: { job_id: submitted.job_id },
  }));
  if (receipt.evidence_kind !== "submission_receipt" || receipt.physical_qualification !== false) {
    throw new Error("evidence boundary was not preserved");
  }

  const cancelled = data(await client.callTool({
    name: "cancel_job",
    arguments: { job_id: submitted.job_id, reason: "CI smoke test complete" },
  }));
  if (cancelled.status !== "CANCELLED" || cancelled.execution_performed !== false) {
    throw new Error("cancel_job failed to cancel the inert queued request");
  }

  const report = {
    experiment: "EIS-MCP-CONDUCTOR-INTERFACE-001",
    target,
    negotiatedProtocolVersion: (transport as any).protocolVersion ?? null,
    serverInfo: client.getServerVersion() ?? null,
    discoveredTools: names.sort(),
    requiredToolsPresent: true,
    capabilityBoundary: "passed",
    concurrentSubmissions: 2,
    concurrentAdmission: "passed",
    submitInspectEvidenceCancel: "passed",
    executionPerformed: false,
    physicalQualification: false,
  };
  const output = JSON.stringify(report, null, 2);
  await writeFile("eis-mcp-conductor-interface-report.json", output + "\n", "utf8");
  console.log(output);
} finally {
  await client.close();
}
