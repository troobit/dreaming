# Efficacy and cost efficiency: findings for a later spec

Backlog item 3 (a dream must be worth what it costs). What exists, what the
real records show, and what a spec has to decide. Checked 2026-12-04.

## What the run already records

- Cost: `calls` has `role`, `backend`, `model`, `tokens_in`, `tokens_out`,
  `usage_estimated`, `seconds` per call; `runs.active_seconds` and `runs.budget`.
- Yield: `steps` (Read states), `observations.run`, `rejections`,
  `patterns.created_run`, `knowledge_revisions.originating_run`, `changes.run`
  with `status`, `learning.run`, `effect.py` for applied changes.
- The report's "Cost and yield" section (`report/sections.py` `cost`) puts
  these side by side: spend by role with shares, and whole-dream spend per
  unit of each yield. It counts; it does not judge.

## One real dream (dream-20261124-113821-3cd2, complete)

- 2,877,267 tokens, 1,058 minutes of model time (194 of 195 calls on lmstudio).
- Reader 2,814,064 tokens (98%) and 1,022 minutes (97%); reviewer 53,467
  tokens (2%) and 36.5 minutes; probe 9,736 tokens, no seconds recorded.
- 121 sessions read (107 skipped, 1 failed), 238 observations accepted: about
  23,800 tokens per session read, 12,100 tokens and 267 model seconds per
  observation.
- 0 knowledge revisions and 0 changes, so no ratio for either. The whole home
  holds 2 knowledge revisions from 1 run and no `changes` row.

## Data that is missing

- Money. No price per token or per backend is recorded, so cloud spend cannot
  be stated, and local tokens (free, but slow) cannot be told from cloud tokens
  except by backend name. Item 4 (budget counting cloud spend) needs the same.
- Probe calls record no `seconds`.
- Spend per phase: `calls.step_key` does not join `steps.key` (reader keys end
  `#pN`, probes have no step), so the report groups by role. A spec wanting
  per-step time needs a phase on the call or a documented key rule.
- Wall-clock per step: `steps` has no start or end time. Only call seconds and
  the run's `active_seconds` exist, so time outside model calls is one number.
- Spend per yield: the ratios divide the whole dream by each yield. Nothing
  links a knowledge entry or change to the calls that led to it.
- Value. Nothing records whether a knowledge entry was later used, or what a
  change saved. `effect.py` measures recurrence after applied changes only.
- Skipped work: 107 of 229 sessions were skipped; whether a skip cost tokens
  is not separated from reads that produced nothing.

## For the spec to decide

- The unit of benefit: observations are cheap to produce and prove little;
  knowledge entries and adopted changes are the outcome. Which one gates?
- The comparison: against the dream's own history (trend per run), or against
  the cost of running a stronger model directly on the work?
- Whether local time counts as cost, and at what rate against cloud spend.
- When a dream with no knowledge and no changes (as above) is a failure, and
  when it is a normal early dream that only gathered evidence.
- Where stop or scale-down acts: before the run (plan), between phases, or as
  advice in the report only. Any of these changes `budget.py`/`run.py`.
- Whether the ratios belong in `dream` CLI output or the API as well; today
  they are in the HTML report only.
