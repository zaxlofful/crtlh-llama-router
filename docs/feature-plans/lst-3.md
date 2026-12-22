# LST-3 — Hide models from listings

Source: llama-router model feature checklist, v0.35.1.

## Scope

Add per-model hide-from-lists and per-key show-groups-only settings. Hidden models remain routable by authorized name and as group members. Test list filtering separately from authorization.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
