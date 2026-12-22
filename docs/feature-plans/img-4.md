# IMG-4 — Return actionable image routing errors

Source: llama-router model feature checklist, v0.35.1.

## Scope

Return HTTP 400 when no eligible model can process an image, naming the requested model and listing only image-capable models authorized for the key. Never strip images or fall back to text-only responses. Test authorization, unknown capability and upstream rejection.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
