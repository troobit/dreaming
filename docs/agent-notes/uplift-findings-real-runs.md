# Findings from real dream runs (not fixed)

Read from a private copy of `~/.dreaming/dreaming.db` and `~/.dreaming/runs/*/run.log` on 2026-12-04. Nothing here was fixed; the time box ran out before a safe change could be made and tested. Ranked by value.

## 1. A run whose review failed ends `complete`

- Run `dream-20261124-113821-3cd2` (budget 4,000,000 tokens, 229 sessions): 121 read steps done, 1 read failed, 107 read skipped, and the single review step `failed` ("the reviewer output did not match its schema twice on lmstudio: $: expected object"). `runs.status` is `complete`, `runs.error` is empty, exit code 0.
- Cause: `Runner._loop` in `src/dreaming/run.py` returns `complete` whenever `steps.next_ready` finds nothing, whatever the states of the finished steps. `InputFailed` marks the step `failed` and the loop carries on.
- Cost of that run: 63,531 active seconds (17.6 h), 2,151,912 tokens in and 506,196 out on reader calls, and no review output at all.
- Possible fix: return `partial` (with an error naming the failed steps) when a review step, or any step, is `failed`. Check `specs/dreaming` for the intended meaning of `complete` first; tests in `tests/test_run.py` may assert `complete` after a failed input.

## 2. Invalid-schema attempts are expensive on a slow local backend

- Same run: 5 reader calls with outcome `invalid` used 155,956 tokens and 3,352 s (longest 1,038 s); 2 reviewer calls with outcome `invalid` used 53,467 tokens and 2,188 s (longest 1,274 s). All errors are `$: expected object`, i.e. the output was not a JSON object at all.
- The second attempt on the same backend with the same prompt failed the same way for the reviewer. A fallback backend for the reviewer role, or a cheaper repair of the output, would have saved the run's result.

## 3. Read share overshoot and skipped sessions

- Same run: 107 of 229 read steps were skipped with "Read share of the token budget used (2814221 of 2800000)". The share is only checked before a call, so the overshoot (14,221 tokens) is small and expected. The waste is that 47% of the selected sessions were never read, and the plan was made without an estimate of what the budget could cover.
- Possible fix: have the planner or `dry_run` estimate tokens per session (mean here: about 14,400 per reader call) and warn when the selection cannot fit the Read share.

## 4. A run that did nothing ends `partial` with 51 pending steps

- Run `dream-20261126-004820-43bf`: LM Studio refused the connection on the first step; the run ended `partial` after 70 s with 50 read steps and 1 review step still `pending`. The run row's error is "no backend is left for the reader role" with no cause; the cause is only in `run.log`. Run `dream-20261126-010705-80cc` (one revision later, same revision string `3db4e60619fa`, so the difference is the error path) does include the backend's message in the error.
- Check whether the unavailable-probe path now carries its reason into `Partial.message`.

## 5. One oversized input ended a run

- Run `dream-20261126-010705-80cc`: 30 reads done, then `read:0867548d9465` got HTTP 400 from LM Studio (prompt larger than the context length) twice and the run ended `partial` with 20 reads and the review pending. Commits `f1c6726` (Q154) and `48d0873` (Q155) address this; no real run since then confirms it.

## 6. Slow reads

- Run `dream-20261126-050848-640d` (discarded, so its calls are gone): `runs.active_seconds` is 24,202 with only 7 read steps logged as done before the interrupt. The run log has no timestamps, so the time per step cannot be recovered. Adding a timestamp to `run.log` lines (`run.log` in `src/dreaming/run.py`) would make this kind of analysis possible after a discard.
