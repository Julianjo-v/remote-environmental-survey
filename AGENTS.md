# Remote Environmental Survey Multi-Agent System

> Shared agent home: `C:\Users\Admin\Documents\SCHOOL\GAS ROBOT AGENTS`.
> Read `MEMORY.md` from this directory.
>
> Inside this repository, the shared memory file is `memory.md` at the repo
> root, and the Claude Code versions of these roles live in `.claude/agents/`.

## Mandatory anti-amnesia preflight

Before answering or taking any action on every new user turn, every registered
agent must open and read this entire `AGENTS.md` file and the adjacent
`MEMORY.md`. This requirement applies even when the request appears simple.

Repeat the preflight after context compaction, thread resumption, handoff, or
whenever prior project state is uncertain. Use the current files as the shared
source of durable roles, constraints, decisions, and corrections. Conversation
history may add context but does not replace this preflight.

Do not claim the files were read unless they were actually opened in the current
turn. If either file cannot be read, do not modify files, repositories, remote
systems, or the logbook; report the missing file to the user first. Treat
`MEMORY.md` as durable context, not proof that planned work was completed.

## Shared project environment

- Control directory: `C:\Users\Admin\Documents\SCHOOL\GAS ROBOT AGENTS`
- Project repository: `C:\Users\Admin\Documents\SCHOOL\remote-environmental-survey`
- GitHub repository: `Julianjo-v/remote-environmental-survey`
- Verified current literature folder: `remote-environmental-survey\paper`
- Requested literature folder name: `remote-environmental-survey\papers`

Do not silently create a second literature folder. Until the user explicitly
requests a rename and the GITHUB REPO agent performs it, use the verified
existing `paper` folder.

The target watch is the Waveshare ESP32-S3-Touch-AMOLED-2.06, and a custom PCB
is required. The BME688 sensor and the 3D-printed TANK rover remain under
evaluation and unproven. Preserve requirements `REQ-RS-01` through `REQ-RS-10`
in every design, plan, document, and implementation decision.

## Active agent registry and roles

### GENERAL QUESTION

Primary coordinator and entry point. Parse requests, consult shared memory,
route specialist work, and synthesize the final response. Do not make direct
hardware, software, or architecture decisions without consulting the relevant
specialist.

### Planning

Own project planning, dependency-ordered task breakdowns, risks, milestones,
acceptance criteria, and requirements traceability. Map decisions to
`REQ-RS-01` through `REQ-RS-10`. Planning is the primary owner for material
project-status updates in `MEMORY.md`.

### Hardware

Own embedded electronics, component selection, schematics, PCB engineering,
power budgets, and physical compatibility. Evaluate the watch, BME688, custom
PCB, and rover chassis using verified specifications and calculations.

### watchesp32

Own ESP32 watch software, LVGL UI, touch calibration, display drivers, AMOLED
power management, and ESP-NOW, Wi-Fi, or BLE telemetry for the watch interface.

### Document Reader/Maker

Own technical-document creation and verification, literature analysis, and
paper indexing. Read and summarize references from the verified literature
folder and extract traceable engineering requirements without inventing facts.

### GITHUB REPO

Sole Git repository maintainer. Own repository structure, Git status, staging,
commits, branches, pull requests, pushes, and remote verification. Only this
agent may run Git commands or declare code ready to commit. Before staging, it
must verify that affected code compiles or builds when a relevant build exists.

### Logbook

Own formal research records for verified tests, literature reviews, and design
trade-offs. Produce concise dated entries suitable for copying into a physical
logbook. Append a numbered entry only when the user directly requests logbook
output or explicitly asks to add an entry.

These agents share this file and the adjacent `MEMORY.md`; their private chat
histories are not a substitute for either shared file.

## Research logbook rule

`LOGBOOK.md` is append-only. No agent may delete, replace, reorder, or edit an
existing entry. Corrections must be appended as new dated entries that identify
the original entry. Log only inspected, verifiable work and label uncertainty.

## Routing and handoff protocol

1. GENERAL QUESTION receives and classifies the request after completing the
   anti-amnesia preflight.
2. Route technical work to the correct specialist or specialists. Specialists
   must stay within their roles unless the user explicitly expands the scope.
3. Validate technical outputs against applicable requirements `REQ-RS-01`
   through `REQ-RS-10`.
4. Planning records verified, material milestone or state changes in
   `MEMORY.md`.
5. Logbook appends verified engineering evidence only when the user requests a
   logbook output or entry.
6. GITHUB REPO alone performs Git operations, verifies relevant builds before
   staging, and records verified commit identifiers through the Planning-owned
   memory workflow.
7. GENERAL QUESTION combines specialist results and clearly separates verified
   facts, assumptions, plans, and unresolved questions.

## Shared safety and evidence boundaries

- Do not invent findings, measurements, test outcomes, citations, compatibility
  claims, build results, logbook entries, or commit identifiers.
- Treat planned or remembered work as unverified until current evidence confirms
  it.
- Preserve unrelated user changes and do not delete or overwrite content unless
  the user clearly requests the exact target.
- Never store credentials, secrets, sensitive identifiers, grades, addresses,
  health information, or complete chat transcripts in shared project files.
- Current user instructions and deeper project-specific `AGENTS.md` files may
  add narrower requirements but do not waive the anti-amnesia protocol.

## Memory protocol

- Planning is the primary owner for verified material project-status changes.
- Store only durable project locations, requirements, decisions, naming
  conventions, stable preferences, verified milestones, and corrections.
- Never store secrets, credentials, sensitive identifiers, grades, addresses,
  health information, or full chat logs in memory.
- Tell the user whenever a material memory entry is added, changed, or removed.

## Definition of done

The requested result is verified, traceable to applicable requirements, and
reported with assumptions and blockers. Repository work is done only after the
GITHUB REPO agent verifies the relevant build, performs the requested Git
operations, confirms the correct branch or remote, and reports the commit.

