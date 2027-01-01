# Decision log

Record durable decisions once, with rationale and links to supporting evidence or pull requests. Supersede rather than silently rewrite accepted decisions.

| ID | Decision | Status | Reference |
| --- | --- | --- | --- |
| D001 | The canonical database stores provider-neutral financial facts. | Accepted | docs/ARCHITECTURE.md |
| D002 | Source evidence, normalized facts, derived calculations and presentation remain separate. | Accepted | docs/ARCHITECTURE.md |
| D003 | Trade Republic is an input adapter, not a core dependency. | Accepted | docs/ARCHITECTURE.md |
| D004 | Analytical metrics and tax interpretations are not canonical without explicit approval. | Accepted | docs/ARCHITECTURE.md |
| D005 | GitHub is the authoritative project knowledge store; Neon is persistent development data. | Accepted | AGENTS.md, docs/STATUS.md |
| D006 | Draft PRs are not merged and production is not changed without Product Owner authorization. | Accepted | AGENTS.md, CONTRIBUTING.md |
| D007 | The project follows the ThinkNew CMS continuity workflow, adapted to investments. | Accepted | AGENTS.md, CONTRIBUTING.md, docs/STATUS.md |
| D008 | Retain public repository visibility and existing illustrative financial values for PR #17. The PO accepts the residual association risk at this consolidation boundary; no direct personal identifier was found in the reviewed manual-correction document. Provenance as real or synthetic is not established, and indirect linkage is not ruled out. Existing prohibitions on private financial data, credentials and unredacted source evidence remain unchanged. No history rewrite is authorized. | Accepted by PO, 2027-01-01; N1 accepted as P2 by independent reviewer; reopen if real provenance is confirmed | docs/VALIDATION.md, PR #17 |
| D009 | Preserve the previously documented bounded manual correction calculation in docs/MANUAL_CORRECTIONS.md as a development example. The gross-from-net calculation in that document is not a generally approved Portuguese tax policy or fiscal certification; no additional business interpretation or code change is authorized by this entry. | Existing documented scope recorded; general tax policy remains open | docs/MANUAL_CORRECTIONS.md |

## Open decisions

- analytical metric definitions and viewer behavior;
- Portuguese tax policies and reporting interpretations;
- external synchronization write policy;
- production deployment and credentials;
- future jurisdiction support.

Open decisions require investigation, documented alternatives and explicit Product Owner approval before implementation.
