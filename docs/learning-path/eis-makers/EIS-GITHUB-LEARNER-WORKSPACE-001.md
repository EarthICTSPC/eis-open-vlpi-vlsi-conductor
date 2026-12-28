# EIS-GITHUB-LEARNER-WORKSPACE-001 — Own the workspace, reproduce the work

**Status:** proposed Maker 101 learning activity; not a conformance gate.  
**Audience:** Explorer-to-Maker transition; recommended for Makers and Builders.  
**Upstream:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`, branch `main`.  
**Execution:** GitHub Actions when available, or the identical local command. Docker is not required.

## Purpose

Give each learner a durable workspace they control and teach the difference between source access, execution, and evidence. The exercise is complete only when the learner independently checks an LLM's claims against repository files and test results.

> **A learner's workspace belongs to the learner; EIS upstream is not the default destination for learner submissions.**

The learner owns the workspace. The learner chooses the mentor. EIS defines the learning objectives. Conductor governs the work. Evidence demonstrates the result.

## Roles and boundaries

| Part | Responsibility |
|---|---|
| EIS upstream | Authoritative public curriculum, exercise specification, reference tests |
| Learner fork/workspace | Learner-owned branches, experiments, commits and permitted evidence |
| LLM | Optional learning mentor and engineering assistant; capability depends on the complete app/tool configuration |
| GitHub Actions / local runtime | Executes the same prescribed test command |
| Conductor | Where deployed, governs task identity, authorization, lifecycle and evidence custody |
| Human reviewer | Retains acceptance authority |

A GitHub URL does not grant an LLM repository access. A fork does not grant an LLM access to the fork. Test each complete model + application + connector + permission configuration. Never grant broad GitHub permissions merely to make an exercise convenient. Prefer read-only access; if a task needs writes, use a separate disposable learner-owned repository and narrowly scoped authorization.

## Three ways to participate

- **Explorer:** browse the public repository, read the exercise and ask an LLM questions. Forking is optional; no Docker or local installation is required.
- **Maker:** fork the repository, create a personal branch, make a small change, run the prescribed test in Actions or locally, and preserve evidence. A fork is recommended because the learner controls the durable working record.
- **Builder:** use Codespaces or a local development environment for larger projects and specialist tools. Introduce containers only when an exercise has a concrete reproducibility or deployment need.

GitHub is the workspace and durable record, not itself the execution environment. Actions, Codespaces and local tools are execution environments. Docker packages environments; it is optional infrastructure, not a prerequisite for beginning to learn.

## Before starting

1. Sign in to GitHub and open the authoritative upstream repository: [EarthICTSPC/eis-open-vlpi-vlsi-conductor](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor).
2. Confirm the exercise revision and source commit you are using.
3. Fork the repository into a workspace you control. A fork of a public repository is normally public; do not put private learner work or personal records in it.
4. In your fork, confirm the EIS repository is the upstream source. If using Git locally, `git remote -v` should show your fork as `origin` and EIS as `upstream`.
5. Create a branch such as `learn/github-workspace-001`. Do not work directly on the default branch.

No pull request to EIS upstream is required. You may propose a public curriculum improvement later, but your exercise submission stays in your own workspace unless you deliberately choose otherwise.

## Run the exact exercise

The exercise's deterministic test is:

```bash
python -m unittest discover -s docs/learning-path/eis-makers/workspace-001/tests -p 'test_*.py' -v
```

The same command is used locally and by the supplied GitHub Actions workflow. It requires Python 3.12 and the Python standard library; no Docker image, API key, paid service, MCP server, private PDK or foundry account is required.

### GitHub Actions path

1. Open the **Actions** tab in your fork.
2. If GitHub asks, enable workflows for the fork. Fork workflows may be disabled until the owner enables them.
3. Run the **EIS learner workspace exercise** workflow using the workflow-dispatch control, or push a branch change if the workflow trigger is enabled.
4. Open the run and inspect the test output. Complete the evidence record using the versioned example; do not treat the workflow log alone as the full learner submission.

The workflow declares `permissions: contents: read`. Its third-party actions are pinned to full commit SHAs. It does not need repository write permission, secrets or external services.

### Local path

Install Python 3.12, clone your fork, check out your exercise branch, and run the exact command above from the repository root. If Actions is unavailable because of account limits or organization policy, the local path is an equivalent way to run the test. Record that the execution mode was local; do not label it as a GitHub Actions run.

## Preserve an evidence record

Use [the evidence schema](workspace-001/evidence.schema.json) and [the example record](workspace-001/evidence.example.json). The record must include:

- `schema_version` and `exercise_id`;
- exact repository URL, source commit and learner branch;
- execution mode (`github_actions` or `local`);
- runner/OS information when available, Python version and exact command;
- action references and full SHAs for Actions runs (empty for local execution);
- test outcome and exit code;
- fixture classification (synthetic/public only);
- LLM review status, the claim made by the LLM, and the learner's independent comparison.

The test result alone is not the completed learning deliverable. Complete the LLM comparison fields after review. If no LLM was used, record `NOT_USED`; do not invent a claim. Preserve failed runs as well as successful ones. Hashes establish byte identity, not correctness or authorship.

## Required LLM comparison — the EIS lesson

Ask an LLM to review a small, specific change in your fork. Give it only the access required for that task. Record its concrete claims, for example: which file it inspected, what test it believes ran, and what result it predicts.

Then independently check:
1. Does the cited file and line actually exist in the learner's branch?
2. Does the exact test command run, and what is its actual exit code?
3. Does the workflow/log or local output support the LLM's statement?
4. Did the LLM claim source access or execution that the evidence does not establish?

Record agreement, disagreement or an unresolved result. This comparison is mandatory for completion. An LLM's assertion is not evidence; a passing test is evidence only for the checks that test actually performs.

This activity is a curriculum exercise. It is **not** R1–R8 repository-access conformance evidence for any model, does not establish PR #181 live integration, and does not authorize Conductor services or external writes.

## Privacy and safe practice

- Use only synthetic or public fixture data.
- Never commit passwords, API keys, tokens, private keys, personal learner records, private submissions or restricted PDK material to a public fork.
- A public fork is public by default; use an appropriately private learner-owned workspace for private work.
- Do not grant broad LLM connector permissions. Use minimum necessary scopes and inspect proposed changes before accepting them.
- Do not run destructive, paid, production, foundry or fabrication operations.
- Do not open a pull request to EIS upstream unless you intentionally want to propose a public contribution.

## Completion checklist

- [ ] I identified the EIS upstream repository and exact source commit.
- [ ] I created a learner-owned fork/workspace and a personal branch.
- [ ] I confirmed the upstream relationship (where Git remotes are available).
- [ ] I made and committed a harmless change.
- [ ] I enabled fork Actions if needed, or ran the identical local command.
- [ ] I preserved the versioned evidence record and actual execution mode.
- [ ] I recorded an LLM claim, or explicitly recorded that no LLM was used.
- [ ] I independently compared the claim with source and test evidence.
- [ ] I kept secrets and private learner data out of public repositories.

## Non-claims

Completing this activity does not prove general Git proficiency, LLM repository access, production security, distributed Conductor correctness, photonics correctness, or institutional acceptance. It demonstrates one bounded, reproducible learner-workspace exercise with an explicit evidence trail.
