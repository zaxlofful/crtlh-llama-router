# IMG-3 — Route images to capable models

Source: llama-router model feature checklist, v0.35.1.

## Scope

Filter known-no candidates in direct, group, fallback and chaos routes. Prefer yes over unknown, allowing unknown only when no yes is available. Reconsider affinity when images arrive. Preserve text-only behavior and expose skipped reasons in Route Explorer. Test all routing paths.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
