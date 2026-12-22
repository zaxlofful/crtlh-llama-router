# IMG-6 — Build the vision group automatically

Source: llama-router model feature checklist, v0.35.1.

## Scope

Provide a managed vision group populated from known image-capable models. Show capability badges and warn about mixed groups. Define collision handling for manually managed vision groups and refresh on rediscovery. Test overrides and provider removal. Depends on IMG-1.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
