# IMG-1 — Model image capability discovery

Source: llama-router model feature checklist, v0.35.1.

## Scope

Persist yes/no/unknown per provider and model. Probe Ollama /api/show, llama.cpp /props, LM Studio and OpenRouter metadata where available. Preserve explicit admin overrides across rediscovery. Offer an opt-in one-image probe for local providers only. Test conflicting providers, unknown metadata, override persistence and reprobes.

## Implementation and verification

- [ ] Inspect current behavior and confirm assumptions against the current main branch.
- [ ] Implement the scoped behavior with backward-compatible defaults.
- [ ] Add automated regression tests for the acceptance cases above.
- [ ] Document configuration, limitations and user-visible behavior where applicable.
- [ ] Run the relevant tests, lint and type checks.

This plan is independent of other feature proposals. Implement dependencies explicitly where required.
