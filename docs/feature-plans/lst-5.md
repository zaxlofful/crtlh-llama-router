# LST-5 — Publish and respect context length

Source: llama-router model feature checklist, v0.35.1.

## Scope

Expose known context length in /v1/models. Publish the smallest known length among available group members with explicit handling of unknown lengths. Skip models with insufficient context using a documented token estimate and output reservation. Test boundaries and unknowns.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
