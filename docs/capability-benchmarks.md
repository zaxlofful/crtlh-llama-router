# Capability benchmarks

Open **Benchmarks → Capability benchmarks** as an administrator. Select a
provider and one of its discovered models, then run a suite. Results are saved
for later inspection. The latest 50 runs are retained when a new run starts; a selected
run can be deleted or cancelled. A router restart interrupts active runs.

## Suites

- **GSM8K** uses the first 32 questions of the public
  [GSM8K test split](https://github.com/openai/grade-school-math/blob/master/grade_school_math/data/test.jsonl).
  Select 1–32 samples. The final numeric value is compared with the reference
  answer. This is a deterministic subset and a simple zero-shot prompt, so
  its score is not directly comparable with the full official benchmark.
  The bundled subset is MIT licensed; see
  [the license](../src/llama_router/benchmark_data/LICENSE-GSM8K.txt).
  Its source blob is `e4c2ff4942b9a78bd74f04141224c11e28d12dc9` and the
  bundled file SHA-256 is
  `6b1b25e3c772d87e36c01839e3b91e910793caae412785024700e2c270176bb9`.
- **ARC-Challenge** uses the first 32 questions of the public
  [AI2 Reasoning Challenge test split](https://huggingface.co/datasets/allenai/ai2_arc).
  Select 1–32 samples. The model must return the correct choice letter.
  The data is [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Attribution and source details are in
  [the dataset notice](../src/llama_router/benchmark_data/NOTICE-ARC.txt).
  This zero-shot subset is not a full ARC benchmark score.
- **Context** tests retrieval at 10%, 50% and 90% of synthetic filler, plus
  combining two facts. It runs each size up to the selected maximum.
  Sizes are character-based estimates, and the report shows actual prompt
  tokens when the provider returns usage. These tests are inspired by
  [RULER](https://github.com/NVIDIA/RULER) and do not reproduce its scoring
  or establish an exact context-window limit.
- **Format** checks exact text and JSON responses with deterministic local
  rules. These are smoke tests, not official
  [IFEval](https://github.com/google-research/google-research/tree/master/instruction_following_eval)
  scores.

Each case reports pass/fail, elapsed time, available prompt token count, and a
short answer excerpt or error type. A failed request is shown as an error.
The router stores reports in its existing settings key/value store under
`capbench:` keys. These reports do not affect provider routing or existing
speed benchmarks.

Runs send prompts directly to the selected provider. Large context runs can
consume substantial tokens and incur cloud charges. Runs use bulk-priority
provider slots and have a 120-second timeout per case, including queue time.
Two providers can be evaluated at once. For standardized full-dataset
comparisons, use the upstream benchmark tools with their documented settings,
such as [LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness).
