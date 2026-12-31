# Shared Knowledge Sources

Before making infrastructure or connector decisions, consult the common repositories:

- [thinknew-infrastructure](https://github.com/ajmeireles/thinknew-infrastructure)
- [thinknew-connectors](https://github.com/ajmeireles/thinknew-connectors)

## Use of the sources

### thinknew-infrastructure

Use it for:

- provider and platform capability inventory;
- Cloudflare, GitHub Actions, Docker and database-related infrastructure evidence;
- security and operational constraints;
- reproducible qualification results;
- current status and known limitations.

The repository's catalogue is authoritative for the qualification state of a capability. A documented component is not automatically implemented, accessible, or tested for this project.

### thinknew-connectors

Use it for:

- connector architecture and integration contracts;
- reuse of existing connector patterns;
- authentication and scope boundaries;
- connector security constraints;
- tested versus untested integration behavior.

The current connector status must be checked before assuming Cloudflare compatibility, external authentication, or free-tier suitability.

## Project rule

For Neon, Cloudflare Worker/API, Hyperdrive, or connector-related work:

1. read the relevant current files in both common repositories;
2. distinguish the states DOCUMENTED, REPORTED, VERIFIED, PASS, NOT_TESTED, and BLOCKED;
3. use official provider documentation for gaps;
4. run a bounded qualification test before treating a capability as available;
5. record project-specific evidence in this repository.

No secret, private endpoint, customer data, or unreviewed operational identifier may be copied from the common repositories into this public project.
