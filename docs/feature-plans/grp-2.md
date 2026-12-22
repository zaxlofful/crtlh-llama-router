# GRP-2 — Support precision-aware groups

Source: llama-router model feature checklist, v0.35.1.

## Scope

Parse precision metadata or recognized names including bf16, fp16, 8bit, INT4, 4bit, oQ6e and oQ4e. Display precision or unknown and allow an optional minimum per group. Define comparison rules for floating and quantized formats. Test unknowns and minimum filtering.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
