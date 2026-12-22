# GRP-3 — Suggest groups of equivalent models

Source: llama-router model feature checklist, v0.35.1.

## Scope

Suggest grouping equivalent model releases across providers. Exclude uncensored and modified variants and keep distinct versions apart. Require explicit approval before creating any group. Test false positives and existing groups.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
