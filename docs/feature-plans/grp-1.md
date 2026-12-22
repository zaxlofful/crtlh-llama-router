# GRP-1 — Support ordered model groups

Source: llama-router model feature checklist, v0.35.1.

## Scope

Add fastest and ordered modes for router-wide and private groups. Ordered mode selects the first available member and uses speed among its providers. Add dashboard drag ordering and preserve order on save. Test unavailable members and default compatibility.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
