# IMG-2 — Detect image inputs before routing

Source: llama-router model feature checklist, v0.35.1.

## Scope

Parse image_url, input_image, Anthropic image content blocks and Ollama images fields across all messages before candidate selection. Ignore text and tool schemas mentioning images. Test each wire format, earlier turns and false positives.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
