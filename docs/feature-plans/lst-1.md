# LST-1 — Label model types in listings

Source: llama-router model feature checklist, v0.35.1.

## Scope

Classify chat, embedding, reranking and safety models using available metadata. Publish type in /v1/models and /api/tags, add per-key chat-only listing, and reject chat requests to non-chat models clearly. Test unknown types and compatibility.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
