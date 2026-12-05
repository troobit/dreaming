# Local-model trial dream (2026-12-04/05)

One small real dream with every tool-free role on LM Studio (`8-bit`,
Qwen3.8-27B 8-bit MLX, loaded at 32,768 tokens, `structured_output = false`),
run from `main` at 371d5b6 in an isolated home holding a private copy of the
owner's store (259 observations, 54 patterns from earlier local dreams).
`~/.dreaming` was only read. Counts only; the content is private.

## Setup

- `DREAMING_HOME` at a temp dir; config copied from the owner's with
  `[currency]` and every `[repositories.*]` removed, `auto_apply = false`,
  budget 4 sessions, 240,000 tokens, 90 minutes, reserve 0.5; reader, reviewer
  and replayer on `["lmstudio"]`, researcher and author on `["codex-local"]`.
- `dream run --until 2026-12-04`, because the newest sessions were the earlier
  smoke test's own calls (see "Found and fixed").
- The model was loaded with `lms server start` and `lms load 8-bit -c 32768`;
  dreaming never loads one.

## Result: run `dream-20261204-111205-7d8e`, `complete`

- Read: 4 sessions (1 Codex, 3 LM Studio log sessions), 4 calls, all
  schema-valid on the first attempt, 846 s in all (140 to 298 s each).
  7 observations, 1 rejection (a quote that did not match). No shortened
  entry ids. 2 of 7 are `tool_prompt` (earlier local dreams: 156 of 259),
  0 `user_statement`, 7 distinct keys. Too few to judge the reader prompt.
- Review: one step over the whole store. 79 patterns reviewed, 46 new,
  4 knowledge items written, 0 candidates. Rejected: 1 candidate (its lens may
  not propose a learning) and 2 merges naming fewer than two patterns.
- The 4 knowledge items each rest on `user_statement` evidence, state what a
  tool should do next time, and give counts in `confidence_basis` (2 medium,
  2 low). The earlier local dreams produced 2 items in total, one of them
  resting on instruction-file quotes. This is the first evidence that the
  uplift reviewer prompt works on the local model.
- Cost: 62,769 tokens, 103 minutes of run time, of which 60 minutes were two
  reviewer attempts that timed out.

## The reviewer runs at the call timeout

- Reviewer attempts: `timed out` at 1,800 s, `timed out` at 1,800 s, then `ok`
  in 1,735 s (24,396 tokens in, 15,607 out). The first timeout happened at 2%
  battery and across a hibernate, the second on mains power.
- The model writes about 9 tokens a second whatever the role (reader mean
  8.8 over 217 calls, reviewer 8.9 to 9.2), reasoning included. Time is
  therefore output tokens: a reviewer answer of 7,700 to 15,600 tokens takes 14
  to 29 minutes. The stored JSON was 16 KB, so about two thirds of the output
  was reasoning.
- Fixed: a backend may set its own `call_timeout_seconds`
  (`config.call_timeout`); 0 keeps `thresholds.call_timeout_seconds`.
- Fixed after the trial: LM Studio replies are streamed and the limit starts
  again with every piece, so a slow reply is no longer cut off; the reply is
  bounded by `max_tokens` = the loaded context (about an hour at 9 tokens a
  second for 32,768). See `backends-and-roles.md`.
- Not fixed: an attempt that does fail late is retried at full cost on the
  same backend. With `reviewer = ["lmstudio"]` only, two
  timeouts fail the review and the dream's reading yields nothing that dream.

## Open: no room is reserved for reasoning

- The reviewer input was 24,396 real tokens, 74% of the loaded context:
  `roles.OUTPUT_SHARE` keeps 25% (8,192 tokens) for the reply. The reply was
  15,607 tokens, so prompt plus reply was 40,003 against a 32,768 context.
  The answer was still schema-valid. What LM Studio's MLX engine does past the
  loaded context was not checked (a GGUF engine would stop or drop part of the
  prompt, depending on its overflow setting).
- Until this is decided, load the model with more context than the config's
  `context_tokens`: inputs are sized from the config value, and the adapter
  only refuses a prompt larger than the loaded context.

## Found and fixed: another home's dream calls read as user sessions

- The dry run's four newest sessions were the Claude calls and probe of the
  smoke test's dream, made from a temp `DREAMING_HOME`. `_dream_run` knew a
  dream's own sessions by the calls table, the `dream-` thread id, or a project
  under this home, so calls from any other home were `subject = user`. The
  owner's next dream would have read them with the user lenses.
- Now a project path holding `/runs/dream-<stamp>-<hex>/` or ending
  `/probes/<backend>/work` is a dream's (`sessions._OTHER_HOME`,
  `tests/test_selection.py::test_calls_made_from_another_dreaming_home_are_subject_dreaming`).

## Gotchas for whoever repeats this

- A temp home under `/private/tmp` can be cleared by a reboot. To move a home,
  replace its path in `config.toml` and `runs/<id>/snapshot/config.json`
  (`scan.names_file`).
- SIGTERM stops a dream only after the call in flight returns, which on this
  model can be 30 minutes.
- `dream resume` after a hibernate worked: the interrupted review was retried
  and the four reads were not repeated.
- `pmset -g batt` showing `Battery Warning: Final` is a reason to expect slow
  calls; the first timeout cannot be told apart from throttling.
