# LST-2 — Suggest case-only model aliases

Source: llama-router model feature checklist, v0.35.1.

## Scope

Suggest aliases for provider model names differing only in case. Preserve precision and version distinctions and require approval. Test case collisions, existing aliases and non-equivalent names.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
