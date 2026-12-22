# LST-4 — Allow private groups without listing members

Source: llama-router model feature checklist, v0.35.1.

## Scope

Allow a key to list and use an explicitly authorized private group without exposing its members. Preserve administrator limits and prevent direct access to unauthorized members. Test group ownership, restrictions and bypass attempts.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
