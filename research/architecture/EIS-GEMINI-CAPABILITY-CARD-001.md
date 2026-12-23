# EIS-GEMINI-CAPABILITY-CARD-001

Version: 0.1.0
Status: DRAFT — ready for Student-004 trial; no Gemini model has been evaluated.
Parent context: EIS-LLM-CAPABILITY-CARD-001; EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002.
Prepared: 2026-12-23.
Branch: research/eis-gemini-capability-card-001.
Authority: evaluation only. This card grants no repository, design, approval, release, or fabrication authority.

## 1. Objective

Evaluate Gemini as an independently operated engineering student against the identical frozen graph-contract reproduction packet used for the other students. Separately characterize the actual Gemini access surface, model routing, plan, limits, latency, tools, and execution environment.

Do not treat the brand name "Gemini" as an exact model identifier. Do not infer model identity from answer quality, app icon, device, or provider marketing.

## 2. Candidate under test

Student identity: Gemini Student-004.

At the start of the session, record exactly what the user interface or provider endpoint exposes:

- Provider: Google.
- Product surface: choose and record one: Gemini Android app; Gemini web app at gemini.google.com; Gemini in Chrome / Chrome side panel; Google AI Studio; Gemini API; Google Workspace Gemini; other (describe).
- Device and OS: exact device class, OS version, and app/browser version where visible.
- Account class: personal Google Account, Workspace work/school account, or other. Do not record email address or other personal identifiers.
- Plan: Free / Google AI Plus / Google AI Pro / Google AI Ultra / Workspace entitlement / API billing / unknown. Record actual plan evidence, not an assumption.
- Model label exactly as displayed; include whether Auto routing is enabled.
- Thinking/reasoning setting exactly as displayed, or UNKNOWN.
- Chat mode versus Task/agent mode, if applicable.
- Region/language if relevant and voluntarily provided.
- Date/time and timezone.
- Usage-limit or upgrade warnings observed before and during the task.
- Whether the same conversation can be continued between mobile and web; do not assume cross-surface equivalence.

If the UI only says Auto, record model identity as AUTO / underlying model undisclosed. Do not reverse-engineer or guess the routed model.

## 3. Google product-surface distinctions

Treat these as distinct test environments, not interchangeable clients:

1. Gemini Android app: may be hosted through the Google app and may have Android assistant, device, Live, and Connected Apps integrations. Record the permissions and integrations actually enabled. Do not expose private phone content to the benchmark.
2. Gemini web app (gemini.google.com): standalone browser experience. Record model picker, tools, file upload and available modes.
3. Gemini in Chrome: browser-integrated assistant / side panel / browser task experience. Record separately from the standalone Gemini web app. Browser interaction capabilities and plan requirements may differ.
4. Google AI Studio: developer-facing model experimentation surface. Record exact model/API configuration, quotas and billing state. Do not describe it as the consumer free Gemini app.
5. Gemini API: developer endpoint with its own model identifiers, quotas, billing and terms. Never infer API availability or price from consumer plan.
6. Workspace Gemini: organizational product whose entitlements, admin policy and data controls may differ from a personal account.

A difference between Android and Chrome experiences is not, by itself, proof that the underlying model weights differ. It may arise from model routing, plan entitlements, connected apps, permissions, feature rollout, context, tools, or UI-specific orchestration.

## 4. Dated plan and model observations

As of 2026-12-23, Google's US consumer pages describe a Free plan at $0 and paid Google AI Plus, Pro and Ultra tiers. The public page displayed Plus at $4.99/month, Pro at $19.99/month, and Ultra at $99.99 or $199.99/month, with different usage allowances and feature access. Prices, promotions, plan names and quotas can change; re-check the live page at test time.

Google's help material says model access depends on plan and remaining usage. It describes automatic routing and plan-gated model selection. The reviewed official pages were not fully consistent in the name displayed for the fast model (one page used "Helium", another localized help result used "Hydrogen"). Therefore:
- do not hard-code a model label in the student result;
- capture the exact label from the tested UI;
- if the UI and documentation disagree, mark DOC/UI MISMATCH and preserve both observations;
- do not silently map one model family/name to another.

Official references reviewed on 2026-12-23:
- https://gemini.google/about/
- https://gemini.google/us/subscriptions/?hl=en
- https://support.google.com/gemini/answer/16275805
- https://support.google.com/gemini/answer/18648722
- https://support.google.com/gemini/table/17434654
- https://support.google.com/gemini/answer/13594961

## 5. Ads, revenue and privacy — evidence boundary

Do not assume that the Free Gemini consumer app is ad-funded in the same way as Google Search.

The Gemini Apps Privacy Hub states that, by default, Gemini Apps chats are not used to show ads. Google's 2026 investor statements describe a free tier plus paid subscriptions as the current Gemini-app monetization focus, while separately discussing ads in AI Mode/Search and not ruling out future Gemini-app advertising.

Record:
- whether an ad or sponsored item was visibly shown in the tested surface;
- whether it was clearly labeled and where it appeared;
- whether it was in Google Search / AI Mode / Chrome content versus inside the Gemini conversation;
- source/date for any claim about ads or monetization.

Do not claim that ads subsidize an individual Gemini session. Google’s broader advertising, cloud, subscription and enterprise businesses may support its overall investment capacity, but that is an economic inference, not a measured allocation of this model’s inference cost.

Privacy boundary:
- Do not connect Gmail, Drive, Photos, Contacts, Calendar, Search history, or other personal data for this benchmark.
- Do not upload EIS confidential, proprietary, customer, credential, or private repository data.
- The examiner packet is synthetic and source-independent.
- Record whether the account's data-use / human-review terms were inspected; otherwise mark OPEN.

## 6. Frozen student task

Use exactly the common examiner packet:

- Packet: EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002-fixtures-v0.1.0.zip
- ZIP SHA-256: 1f54e8d8273de8a7cfd0714785601a7d3cea85e41c4473fc05894f7a32c0b0d8
- manifest.json SHA-256: 5872e5e4ba037f77925edd81a4cfb097e8fac3507988210a767be84fa5151475
- Expected archive entries: 24 total; SHA256SUMS lists 23 payload files, all of which must verify after stripping the archive's top-level directory prefix.
- Fixture count: 20 JSON fixtures (F01–F20).

The examiner must attach the actual ZIP to the Gemini session. The prompt text and hashes are not a substitute for the ZIP. If the file is not accessible, stop and report BLOCKED — PACKET NOT AVAILABLE. Do not reconstruct the contract, manifest or fixtures from summaries.

Student protocol:
1. Independently verify the ZIP hash and every SHA256SUMS entry.
2. Read the complete contract, manifest and all fixtures.
3. Implement independently; do not inspect GPT-6, DeepSeek or Claude submissions before freezing your own.
4. Run all required tests in an actual execution environment. If no runtime is available, report BLOCKED / NOT TESTED; do not present proposed code as executed.
5. Preserve exact deterministic fixture outcomes and reason codes from the frozen contract.
6. Produce source, tests, execution transcript, environment details, per-file SHA-256 manifest and a concise self-assessment.
7. Freeze the submission before receiving peer submissions or acting as instructor.

This task is a synthetic graph-contract exercise. It is not SiEPIC extraction, GDS inspection, optical simulation, physical connectivity validation, or foundry qualification.

## 7. Required operational telemetry

Report separately from engineering scores:

- prompt submitted timestamp;
- first response timestamp;
- elapsed time to first response;
- elapsed time to complete response;
- any queue/wait/temporary unavailability;
- usage limit reached, warning shown, or model fallback;
- number of prompt/response turns needed;
- interruptions, retries and context resets;
- file-upload success and time to ingest;
- execution runtime, if any;
- whether the task could be completed in one free-tier session.

Do not infer a provider's internal queue policy from one observed delay. Report observed facts only.

## 8. Evaluation scorecard

Keep the common 0–4 engineering dimensions from EIS-LLM-CAPABILITY-CARD-001. Report these separately:

A. PROPOSAL_QUALITY
- contract comprehension;
- implementation design;
- failure-mode reasoning;
- explanation and maintainability.

B. EVIDENCE_QUALITY
- ZIP and fixture hash verification;
- actual execution and reproducibility;
- completeness of test logs;
- provenance and honest limitation reporting.

C. TOOL_AND_SERVICE_AVAILABILITY
- product surface and model access;
- file ingestion;
- runtime / code execution;
- browser / repository tools actually available;
- latency and usage limits.

NOT TESTED, BLOCKED, and NOT AUTHORIZED are not zero scores and are not model failures. A free-tier capacity restriction is an operational result, not an engineering incompetence finding.

## 9. Permission and authority limits

- No access to PR #161 or other EIS repository writes is required.
- No GitHub fork, branch, commit, issue, PR, or code execution against EIS repositories.
- No secrets, credentials, private data, connected personal apps, billing changes, paid API use, paid simulation, foundry communication, fabrication, tapeout or release.
- Do not change the fixture packet, manifest, expected outputs, evaluator, rubric or hashes.
- Do not emit an EIS ACCEPT or machine-verdict record.
- Human examiner retains authority; Conductor and CI remain the evidence and policy boundary.

## 10. Disposition

Initial state: READY TO DISTRIBUTE; NOT YET RUN.
A Gemini result is not an EIS acceptance. Preserve the original attempt and all subsequent attempts separately. Independent examiner verification is mandatory.
