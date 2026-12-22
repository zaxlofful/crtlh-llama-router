# GRP-4 — Set default routing mode per group

Source: llama-router model feature checklist, v0.35.1.

## Scope

Allow a group default routing mode and ensure fast always uses latency routing. Explicit key modes take precedence over group defaults. Test key override, group default and legacy behavior.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
