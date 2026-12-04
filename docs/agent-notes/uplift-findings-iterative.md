# Small, iterative dreams: how carry-over works and what is missing

Findings from reading `budget.py`, `run.py`, `sessions._Selector`, `observe.ReadPhase` and `review.py` with one question: does a small-budget dream make progress, and does the next one continue from it? Only the first item below was changed; the gaps are from reading the code and have no demonstrating test yet.

## What already carries over

- **Unread sessions.** Selection takes unread sessions and unread additions newest first, up to `budget.sessions`. A Read step skipped at a limit records nothing in `sessions_seen`, so the next dream selects the session again. A session read once is not selected again unless it grew (`_unchanged`), and then only from `entries_read`.
- **Unreviewed observations.** Review loads observations from the whole store (`knowledge.counted_observations`), not by run. Observations of a dream that ran out of budget before Review are reviewed by the next dream that reaches Review.
- **Review reserve.** Read steps stop at `tokens × (1 − review_author_reserve)`. Since this work the same share applies to `wall_clock_minutes` (`Budget.read_seconds`); before it, a time-bound dream spent all its time reading and never reviewed (`tests/test_budget.py::test_read_steps_stop_at_the_read_share_of_the_wall_clock`). This extends requirement 1.2 and Q84, which name only tokens; the decision log has no entry for it yet.

## Open gaps, by value

1. **A session larger than the Read share never completes and its partial work is lost.** `ReadPhase.prepare` reads a session in parts (`p1`, `p2`, ...) and the budget is checked before every call. If a limit is reached between parts, `LimitReached` leaves `prepare`, the step is `skipped`, `apply` never runs, and the answers of the finished parts are dropped. The exactly-once call store does not help: the next dream is a new run with new call keys. As the session is still unread and selection is newest first, the next small dream starts on it again and stops at the same place. Until a newer session takes its place it uses the whole Read share of every dream. Fix (in `observe.py`, not done here): when a limit stops a multi-part read, apply the finished parts and record `entries_read` up to the last finished part, so the next dream reads only the rest. The `start = seen["entries_read"]` path in selection already supports that.
2. **Candidates whose Author step was skipped are not picked up.** Author steps are follow-ups of the Review step, and an Author step reads its candidate by `step.input_ref`. If the budget runs out after Review, the steps are `skipped` and nothing in a later dream looks for candidates of earlier runs. Review sets `patterns.last_reviewed_run`, so the pattern is only "due" again with new evidence or after `thresholds.boost_after_dreams` dreams; then the reviewer has to propose it again. Options: (a) the planner of a new dream adds Author steps for unauthored candidates of budget-exhausted runs before any Read step; (b) Review lists unauthored candidates as due. (a) is simpler but spends budget before reading, and needs a rule for stale candidates. This needs a design decision.
3. **One call can spend the whole budget, reserve included.** A call that crosses a limit is never cut off, and a reader part is sized to the reader's context window, not to the budget. With `tokens` below one part (up to the smallest reader context, 200k for the default backends) the first Read call can use more than the total, Review is skipped and the dream ends `budget_exhausted` with nothing reviewed. Options: refuse or warn in `dry_run`/`start` when `tokens × (1 − reserve)` is below the reader's prompt room; or cap the part size by the remaining Read share. Until then, keep `tokens` well above the reader context (see below).
4. **Selection ignores size and the token budget.** `budget.sessions` is the only limit selection knows. A small dream plans up to that many Read steps and opens every candidate document during planning, though it can read only a few. Selection could stop once the estimated tokens of the chosen sessions pass the Read share. Cost today is planning time and a long list of skipped steps in the report, not wrong results.
5. **Newest first with small dreams starves old sessions.** If more sessions arrive between dreams than one dream reads, the backlog is never read. This is requirement 1.3 as written; a share of each dream for the oldest unread sessions would need a requirement change.
6. **A budget-exhausted dream is never resumed (1.6)**, so "continue" always means a new run: new planning, new selection. That is fine for reads (gap 1 aside) but is why gap 2 exists.

## Suggested config for a small, frequent dream

```toml
[budget]
sessions = 5
tokens = 600000
wall_clock_minutes = 30
review_author_reserve = 0.5
```

Why these values:

- `tokens`: the Read share (300k) must hold at least one full reader part (up to the reader's context, 200k by default) plus a second call, or gap 3 applies. With a local reader of smaller context this can go down in proportion: keep the Read share at about 1.5 times the reader's `context_tokens` or more.
- `review_author_reserve = 0.5`: Review reads the whole store's patterns and open observations, not only this dream's, so its cost does not shrink with the dream. The default 0.3 of a small total is too little for Review plus one authoring. The reserve now also holds back half of the 30 minutes.
- `sessions = 5`: planning opens every selected session, and more than the Read share can hold only adds skipped steps (gap 4).
- Run it often. Unread sessions and unreviewed observations carry to the next dream; unauthored candidates do not (gap 2), so prefer a reserve that lets Author run in the same dream as Review.
