# Agent-Independent Project Continuity

## Objective

Any authorised human, ChatGPT conversation or other LLM must be able to resume this project from the repository and its persistent development data, without relying on a previous chat transcript or model memory.

## Sources of truth

Use the following order:

1. GitHub repository contents, commits, branches, pull requests and documented decisions;
2. Neon development database and recorded migration state;
3. Original source documents and their registered hashes;
4. Chat messages only as coordination context.

If sources conflict, the chat must not override GitHub, Neon or source evidence.

## Canonical continuity documents

Start with:

1. [AGENTS.md](../AGENTS.md)
2. [CONTRIBUTING.md](../CONTRIBUTING.md)
3. [docs/STATUS.md](STATUS.md)
4. [docs/DECISIONS.md](DECISIONS.md)
5. [docs/VALIDATION.md](VALIDATION.md)

Then read the relevant domain documents, the active Draft PR and the current CI state.

## Required startup procedure

Before making a change, the continuing agent must:

1. recover the canonical continuity documents;
2. verify the actual branch, commit and active Draft PR;
3. inspect the latest CI runs and available evidence;
4. identify the current migration state before touching Neon;
5. distinguish completed work, open findings, pending decisions and authorized next steps;
6. avoid repeating completed work;
7. avoid inventing decisions that are not recorded in GitHub.

## Decision boundaries

The continuing agent must not create business rules or analytical interpretations merely because the data model makes them possible.

Before implementing a new interpretation:

1. investigate the relevant technical and domain alternatives;
2. record evidence and limitations;
3. present the alternatives to the Product Owner;
4. wait for an explicit decision;
5. implement the chosen interpretation in the appropriate analytical, tax or presentation layer;
6. preserve canonical facts unchanged.

## Data-model principle

The canonical database preserves provider-neutral facts. Analytical calculations and viewers are derived from those facts and may evolve independently. A metric such as annual growth, trailing-period income or CAGR is not canonical unless explicitly approved and documented.

## Handoff requirement

Every meaningful increment must update [docs/STATUS.md](STATUS.md) with:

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
- apply tax or analytical assumptions without explicit approval;
- run destructive database operations without confirming the target and authorization.
