# OTH-1 — Align image request size limits

Source: llama-router model feature checklist, v0.35.1.

## Scope

Align dashboard image validation with server body limits. Introduce an appropriate image-chat size limit while preserving bounded request handling. Include LLAMA_ROUTER_MAX_BODY_BYTES in 413 guidance and document any new setting. Test encoded size, JSON overhead and oversized requests.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
