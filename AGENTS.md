# AI agent instructions

Before working, read this file, CONTRIBUTING.md and docs/STATUS.md. Then inspect the current Git revision, active Draft PR, relevant documentation, tests and open decisions.

## Source of truth

Project knowledge belongs to GitHub. Neon is the persistent development database and original source documents remain evidence. Chat history is coordination context only.

If chat context conflicts with GitHub, Neon or source evidence, use the authoritative project artefacts.

## Engineering rules

- Recover the current state before proposing or repeating work.
- Make the smallest change that satisfies a defined requirement.
- Preserve source evidence and original financial values.
- Keep source evidence, normalized facts, derived calculations and presentation separate.
- Keep the core provider-neutral; broker-specific behavior belongs in adapters.
- Use exact financial types and preserve relevant precision.
- Add targeted tests and record actual results and limitations.
- Never commit credentials, private financial data or unredacted source documents.
- Do not merge Draft PRs or deploy production without explicit Product Owner authorization.

## Decision boundaries

Do not invent tax, accounting, analytical or reporting rules from an available data field.

Before implementing a business interpretation:

1. investigate the relevant technical and domain alternatives;
2. record evidence, assumptions and limitations;
3. present the alternatives to the Product Owner;
4. wait for an explicit decision;
5. implement the decision in the appropriate calculation or presentation layer;
6. leave canonical facts unchanged.

## Session continuity

At the start, recover docs/STATUS.md, docs/DECISIONS.md, docs/VALIDATION.md, the active PR and current CI state.

At the end, update the checkpoint with the exact revision, work completed, evidence, limitations, pending decisions and next permitted task.
