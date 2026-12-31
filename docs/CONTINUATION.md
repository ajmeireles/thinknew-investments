# Agent-Independent Project Continuity

## Objective

Any authorised human, ChatGPT conversation or other LLM must be able to resume this project from the repository and its persistent development data, without relying on a previous chat transcript or model memory.

## Sources of truth

Use the following order:

1. GitHub repository contents, commits, branches, pull requests and documented decisions;
2. Neon development database and recorded migration state;
3. Original source documents and their registered hashes;
4. Chat messages only as coordination context.

If these sources conflict, the chat must not override the repository, database or source evidence.

## Required startup procedure

Before making a change, the continuing agent must:

1. read README.md and the relevant files in docs/;
2. inspect the active Draft PR and its current HEAD;
3. inspect the latest commits and CI status;
4. identify the current migration state before touching Neon;
5. distinguish completed work, open findings, pending decisions and authorised next steps;
6. avoid repeating completed work;
7. avoid inventing decisions that are not recorded in GitHub.

## Current development checkpoint

- Repository: ajmeireles/thinknew-investments
- Active development PR: #16
- Active branch: feat/fifo-normalized-event-bridge
- Base branch: feat/trade-republic-csv-shape-validation
- The PR is Draft and must not be merged without explicit Product Owner authorization.
- The current milestone connects normalized events to the provider-neutral FIFO boundary and preserves documentary evidence, corrections and dividend distribution details.
- Neon is the persistent development database. Versioned migrations remain the schema source of truth.

The active PR and latest repository state must always be re-read because this checkpoint can become stale after subsequent commits.

## Decision boundaries

The continuing agent must not create business rules or analytical interpretations merely because the data model makes them possible.

Before implementing a new interpretation:

1. investigate the technical and domain alternatives;
2. record evidence and limitations;
3. present the alternatives to the Product Owner;
4. wait for an explicit decision;
5. implement the chosen interpretation in the appropriate analytical, tax or presentation layer;
6. preserve the canonical facts unchanged.

## Data-model principle

The canonical database preserves provider-neutral facts. Analytical calculations and viewers are derived from those facts and may evolve independently. A metric such as annual growth, trailing-period income or CAGR is not canonical unless explicitly approved and documented.

## Handoff requirement

Every meaningful increment must update the repository with:

- the exact commit;
- changed files and purpose;
- tests and CI evidence;
- Neon migration/data state when applicable;
- known limitations;
- decisions required from the Product Owner;
- the next permitted task.

No essential project state may exist only in a chat.

## Safety

A continuing agent must not:

- rely on undocumented chat memory;
- merge Draft PRs;
- change production resources;
- expose credentials;
- overwrite original financial evidence;
- apply tax or analytical assumptions without an explicit decision;
- run destructive database operations without confirming the target and authorization.
