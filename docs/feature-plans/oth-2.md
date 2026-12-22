# OTH-2 — Route tool and audio requests by capability

Source: llama-router model feature checklist, v0.35.1.

## Scope

Track tool-calling and audio-input support per provider/model alongside image capabilities. Detect actual tool and audio request content and route only to eligible models, handling unknowns explicitly. Test streaming, fallback and plain text compatibility. Coordinate with IMG-1 capability storage.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
