# EIS-AGENTIZED-LEARNING-COMMONS-001 — Agentized Learning Commons

**Status:** proposed architecture; pilot not yet executed  
**Owner:** Earth ICT, SPC (EIS)  
**Related curriculum:** [EIS Open Photonics Learning Path](../../learning-path/eis-photonics/README.md)  
**Authority:** human educators and the designated EIS academic authority retain acceptance and credential authority.

## 1. Purpose

Define an open, asynchronous learning system in which each learner can work with an individual AI mentor while the curriculum, assignments, evidence requirements, and assessment rules remain institutionally governed and model-independent.

The learner's mentor adapts explanations, examples, pace, and practice to the learner. It does not change the published learning objectives or assessment standard. A separate examiner evaluates submitted work. A human educator or authorized academic authority handles disputed, exceptional, consequential, or credential-related decisions.

## 2. Governing principles

1. **One learner, one private learning relationship.** A learner has a logically isolated mentor context and authorized learning record. This does not require a dedicated model instance; it requires enforceable data and tool-access boundaries.
2. **Curriculum is the source of truth.** Versioned GitHub curriculum defines objectives, prerequisites, lesson materials, exercises, rubrics, and permitted evidence.
3. **The mentor is replaceable.** The learner's portable learning record and versioned contracts must not depend on a particular LLM vendor, model, prompt format, or chat history.
4. **Teaching and examining are separated.** The mentor may coach and provide formative feedback. It must not be the sole examiner of its own teaching outcome.
5. **Evidence outranks model confidence.** A fluent explanation or mentor assertion is not proof of learning. Student work must be reproducible and independently examinable.
6. **Human authority is preserved.** AI agents do not award accredited credit, issue credentials, make consequential placement decisions, or override a human decision.
7. **Privacy by design.** Public curriculum does not imply public learner data. Collect the minimum necessary; keep private records in access-controlled systems; publish only sanitized, consented examples.
8. **Accessible and asynchronous.** A learner can pause, resume, change mentor model, request a human, or continue without a real-time cohort.

## 3. Logical architecture

```text
             EIS CURRICULUM (versioned, public)
        objectives / lessons / exercises / rubrics
                         |
                         v
                EIS CONDUCTOR
       identity • assignment • authorization
       lifecycle • deadlines • evidence custody
       retry/recovery • notifications • audit
                         |
              scoped assignment envelope
                         |
                         v
             LEARNER'S AI MENTOR
       explain • question • scaffold • practice
       adapt pace • formative feedback • refer
                         |
                 learner's own work
                         |
                         v
             PRIVATE LEARNER WORKSPACE
       drafts • submissions • private progress
                         |
                  sanitized submission
                         |
                         v
             INDEPENDENT EXAMINER
       reproduce • inspect • test • rubric
                         |
                         v
              EVIDENCE RECEIPT
                         |
                         v
             HUMAN EDUCATOR / AUTHORITY
       review exceptions • resolve disputes
       accept learning milestone / credential
```

Conductor is the process and authority boundary, not the teacher and not the source of photonics truth. The mentor teaches from approved curriculum. The examiner evaluates evidence against a versioned rubric. The human authority retains final acceptance.

## 4. Agent roles

| Role | Responsibility | Must not do |
|---|---|---|
| Student mentor | Teach, ask Socratic questions, adapt practice, explain feedback | Change objectives/rubric; certify learning |
| Teaching assistant mode | Give hints, examples, debugging support | Submit work on the learner's behalf or conceal assistance |
| Lab assistant mode | Help run approved tools and capture reproducible outputs | Claim simulation is measurement or bypass tool controls |
| Independent examiner | Evaluate work against frozen rubric; reproduce computations | Rely on mentor's self-assessment as proof |
| Conductor | Assign, authorize, route, track, preserve, and verify receipts | Decide scientific correctness from LLM opinion |
| Human educator | Resolve ambiguity, review exceptions, accept milestones | Delegate unreviewed consequential decisions to an agent |

Start with one mentor and one independent examiner. These are distinct roles and permissions; they need not be separate commercial models in the pilot, but the examiner must receive a frozen submission and rubric without relying on the mentor's conclusions.

## 5. Student lifecycle

1. Learner chooses a course and reviews its objectives, data policy, and support route.
2. Conductor creates a pseudonymous learner workspace and issues a scoped assignment.
3. Mentor reads the exact curriculum and assignment versions and teaches the learner.
4. Learner completes work. The mentor may provide formative hints, which are disclosed in the submission provenance.
5. Learner submits a versioned artifact and declares tools/assistance used.
6. Conductor freezes the submission and routes it to an independent examiner.
7. Examiner returns a structured result with evidence, rubric references, and reasons.
8. If incomplete, the learner receives actionable feedback and may revise or appeal.
9. If the gate passes, the record enters human review where required. Only the authorized human or institution accepts the milestone.
10. Conductor preserves the receipt and assigns the next approved learning task.

## 6. Evidence states

Use the following states as lifecycle labels, not as interchangeable claims of mastery:

- `NOT_STARTED`
- `ASSIGNED`
- `LEARNING`
- `SUBMITTED`
- `EXAMINING`
- `REVISION_REQUIRED`
- `EVIDENCE_VERIFIED`
- `HUMAN_REVIEW`
- `ACCEPTED`
- `APPEALED`
- `WITHDRAWN`

`EVIDENCE_VERIFIED` means the specified evidence checks passed. It does not by itself mean institutional credit or certification. `ACCEPTED` is reserved for the authorized human/institutional decision.

## 7. Privacy, safety, and learner rights

- Use a pseudonymous learner identifier in machine-readable task and evidence records.
- Do not place names, email addresses, school identifiers, dates of birth, private conversations, disability/health details, or other sensitive learner information in public GitHub.
- Keep private workspaces and records in access-controlled storage with documented roles, retention, export, correction, and deletion procedures.
- Publicly publish student work only after explicit, informed, revocable consent and sanitization; provide a private alternative without penalty.
- For minors, require an age-appropriate safeguarding design, applicable parent/guardian consent, and educator oversight before enrollment. Do not launch a minor-facing pilot until these controls are reviewed.
- Explain that the mentor is an AI system, not a human professor, therapist, or qualified substitute for a teacher.
- Provide a route to a human educator, appeal, correction, and withdrawal.
- Do not use learning records for advertising, unrelated profiling, model training, or automated consequential decisions.
- Minimize retention; define deletion and backup-expiry behavior before collecting real learner data.

This specification is an architecture proposal, not legal advice or a claim that regulatory compliance has been established.

## 8. Model and provider portability

A mentor implementation must declare its model/provider, version when available, tool permissions, and curriculum version. The learning record must remain readable and exportable if the provider disappears or changes. No assessment outcome may depend solely on hidden chain-of-thought, private model state, or inaccessible chat history.

## 9. Initial implementation boundary

The first pilot should use the existing MZI 101 lesson only:
- one consenting adult learner;
- one learner mentor;
- one frozen assignment and rubric;
- one independent examiner;
- one private workspace;
- one evidence receipt;
- human review before milestone acceptance.

Do not begin with multi-agent classrooms, automated grading at scale, student ranking, credential issuance, or public student portfolios.

## 10. Acceptance gates for this architecture

- [ ] Curriculum objectives and rubric are version-pinned.
- [ ] Mentor receives only the learner's authorized scope.
- [ ] Mentor identifies itself as AI and discloses assistance.
- [ ] Student can export work and switch mentor provider.
- [ ] Examiner can reproduce the submitted evidence independently.
- [ ] Mentor cannot alter the rubric or mark its own work accepted.
- [ ] Private learner data is excluded from public GitHub.
- [ ] Human review, appeal, correction, withdrawal, and deletion paths are documented.
- [ ] A synthetic end-to-end test demonstrates assignment, submission, examination, and receipt custody.

## 11. Related contracts

- [Student Mentor Agent Contract](EIS-STUDENT-MENTOR-AGENT-CONTRACT-001.md)
- [Learning Evidence Contract](EIS-LEARNING-EVIDENCE-CONTRACT-001.md)
- [Photonics Teaching Pilot 001](EIS-PHOTONICS-TEACHING-PILOT-001.md)
- [Student Learning Task schema](schemas/student-learning-task.schema.json)
- [Mentor Assignment schema](schemas/mentor-assignment.schema.json)
- [Learning Evidence Receipt schema](schemas/learning-evidence-receipt.schema.json)

**Current status:** proposed architecture only. No student account, private-data store, live mentor integration, examination service, or completed pilot is claimed.
