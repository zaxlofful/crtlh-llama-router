# IMG-5 — Advertise image support in model APIs

Source: llama-router model feature checklist, v0.35.1.

## Scope

Add input types to /v1/models and /api/tags while preserving standard fields. Support /v1/models?input=image. Groups advertise image support only when an available member can serve images. Test mixed groups and existing client compatibility. Depends on IMG-1.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
