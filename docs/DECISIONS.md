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

## Open decisions

- analytical metric definitions and viewer behavior;
- Portuguese tax policies and reporting interpretations;
- external synchronization write policy;
- production deployment and credentials;
- future jurisdiction support.

Open decisions require investigation, documented alternatives and explicit Product Owner approval before implementation.
