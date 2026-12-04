# Smoke test: one small real dream on the uplift branch

Run on 2026-12-04 from branch `worktree-agent-a5f7cc9ad1f0a12d4`, fast-forwarded
to `uplift-20261204`. No code was changed.

## Setup

- Isolated home: `DREAMING_HOME=/var/folders/mq/ws4rpgbx7v51dg5g76f5wfj80000gn/T/tmp.QIoX7quUT1/home`
  (mode 700, outside any repository). `~/.dreaming` was only read.
- Config copied from the owner's, with: `[instructions]` pointing at this
  worktree and its branch; every `[repositories.*]` table and `[currency]`
  removed; `auto_apply = false`; budget 2 sessions, 300000 tokens, 6 minutes,
  reserve 0.5; every role on `["haiku"]` (claude CLI).
- Commands: `uv run dream config`, `uv run dream run --dry-run`,
  `uv run dream run`, `uv run dream status`. All exited cleanly.

## Result

- Run `dream-20261204-084056-127a`: status `complete`, no error, 3 steps done
  (2 reads, 1 review). 38,214 of 300,000 tokens; 0.4 of 6 minutes.
- Calls: 4, all `ok` on first attempt: 1 probe, 2 reader, 1 reviewer
  (claude-haiku-5-5). No retries or fallbacks.
- Store: 2 sessions seen, 1 observation, 1 pattern, 0 knowledge items,
  0 candidates, 0 changes, 0 rejections.
- The two selected sessions were very small (2 and 5 entries), so this
  exercises the pipeline, not yield. About 9k input tokens per call is mostly
  prompt.

## Checks

- `run.log`: 8 lines, each with a timestamp. Start, each step's start and done,
  and completion are present.
- Report (22 KB HTML): all sections present, no traceback. "Cost and yield"
  renders "Spent by role" and "Produced" tables. Figures are consistent with
  the calls table: role tokens sum to 38,214; shares 49/26/25%; tokens per
  session 19,107; per observation 38,214; zero-count yields show a dash.
- Observation quality against the new reader prompt, on one observation only:
  full entry id (a 36-character UUID, not truncated), kind `user_statement`,
  modality `asserted`, lens `preferences`, subject `user`, short quote. Nothing
  recorded that merely quotes a standing instruction file. One observation is
  too few to judge recall.

## Defects and oddities

- `run.log` timestamps are local time with no offset (`2026-12-04T19:40:56`),
  while `dream status` and the run id use UTC (`08:40:56+00:00`). Not wrong,
  but the two cannot be compared without knowing the zone.
- The probe call has no `seconds` and no `model` in `calls`, so the report
  shows it as 0.0 minutes and 0% of time while it took 26% of the tokens.
- Not exercised: the wall-clock reserve, authoring, research, replay, adoption,
  usage-limit waits. The run finished far under every limit.

## Gotcha for whoever repeats this

`dream status` prints "running 0.4 of 6 minutes" even for a complete dream, so
grepping status output for "running" does not tell you the dream is still
going. Match the first line's state instead.
