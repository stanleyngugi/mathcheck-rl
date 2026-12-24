# Model evaluation, 23 December 2026

40 generated tasks (`num_per_family=10`, `seed=20261223`), 4 samples each, no tools
(Verifiers' `null` harness, `max_tokens=16000`), models served by Prime Inference and
every submission checked by isolated Lean 4.23.0 in a Prime sandbox. The seed isn't one
of the M5 pilot seeds, so the pilot's splits weren't used.

`before.txt` is the published Hub 0.1.2. It rejected any text around the JSON object, which
the prompt didn't say. `after.txt` is the same tasks with the change released in core 0.2.3
and Hub 0.1.3 (working is allowed, the reply has to end with exactly one `json` block, and
the prompt says so).

| Model | Rewarded before | Correct before, ignoring format | Rewarded after | Correct after, ignoring format |
|---|---|---|---|---|
| `google/gemma-4-26b-a4b-it` | 0/160 | 159/160 | 160/160 | 160/160 |
| `qwen/qwen3.5-9b` | 29/160 | 36/160 | 159/160 | 159/160 |
| `qwen/qwen3-30b-a3b-instruct-2507` | 0/160 | 42/160 | 108/160 | 159/160 |

- The "before" replies under the new grader give 159, 33 and 0. The rest of the change for
  Qwen3.5 9B comes from the prompt (its median reply went from 14 to about 970 tokens).
- 51 of Qwen3 30B's remaining rejections are correct answers with no code fence.
- `analyse.py` recomputes every answer in Python. It found no disagreement with Lean's
  accepted or mathematically rejected verdicts in either run. The raw traces it reads
  aren't committed here.
- Verifiers 0.3.0's `null` harness fails with current `openai` releases. It was run with
  `openai<3`.

These are single runs, not a benchmark, and nothing was trained. The default tasks are close
to solved by these models, so they leave little to learn from.
