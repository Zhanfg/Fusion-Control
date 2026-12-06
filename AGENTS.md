# Repository instructions

Start with [IMPLEMENTATION.md](IMPLEMENTATION.md), [FEATURES.md](FEATURES.md), [PROTOCOL.md](PROTOCOL.md), [ROADMAP.md](ROADMAP.md), [UPSTREAMS.md](UPSTREAMS.md), [STATUS.md](STATUS.md).

- Treat the implementation spec as durable requirements; proposed changes need an explicit decision and documented rationale.
- Do not infer runtime support from a manager's name, a configuration fragment, or a successful host test. Distinguish planned, implemented, host-tested, kernel-built, device-tested, stable.
- Respect existing authorization, module signing and platform hardening. Never introduce automatic partition writes, duplicate Root cores, concealed execution, fake security state or forged audit records.
- Separate read-only discovery from privileged changes; fail closed on unknown ABI, dependencies, permissions or compatibility. No hard-coded secrets or personal data.
- Record immutable upstream revisions and licenses before importing code; do not distribute private binaries as source.
- Use small feature branches/PRs, reproducible tests and documented rollback conditions. Preserve stable branches.
- Update STATUS.md with actual evidence and blockers at the end of each task. Do not claim tasks completed if only designed.

Follow VERSIONING.md; never infer a release from an internal development label.
