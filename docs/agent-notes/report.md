# Dream report

Task 29: the `report/` package, `tests/test_report.py`, helpers in `tests/reportkit.py`. Decisions Q69, Q76.

## How it is built

- `report.Writer(home, cfg)` matches `run.Report` (`(conn, run_id)`): `write`, then `open_report` with the run's `requester`. `run.wiring` passes it to the child's runner.
- `write` records the run's tooling inventory (`inventory.record`), renders, writes `<home>/reports/<run-id>.html` (dir mode 0700), sets `runs.report_path` (autocommit), returns the path. `render` alone reads only the store. `config.ensure_home` already refuses a home inside a repository; the writer does not re-check.
- `render` reads only the store, so it can be re-run; an unknown run raises `not_found`.
- `open_report` opens `path.as_uri()` only for requester `user` with `report.open_browser` on; exceptions and a False return are printed (child stdout is `runs/<id>/run.log`), never raised. The browser opens from the detached child, since `dream run` without `--wait` has already exited.

## Sections (`report/sections.py`)

- `SECTIONS` = ordered `(anchor, heading, body)`; body `(conn, run_row, cfg) -> str`; `""` drops the section and its TOC entry. Always shown: statistics, outcomes, knowledge, learning, changes, effect, inventory, unmerged, config-changes. Only when non-empty: sources, candidates, research, forgotten; currency also for every currency run.
- `outcomes` and `effect` come from `effect.py` (`effect-measurement.md`); `inventory` renders `runs.inventory` (`inventory.md`) and shows an empty state when none was recorded. The changes section is task 24's (see `adoption.md`).
- `sections.py` imports `effect as effects` and `inventory as tooling`, because the section functions have the modules' names.
- `sources` ("Sources and integrations", Q137): `unavailable_integrations` lists backends whose latest probe call in the run (`role = 'probe'`, by rowid) is `unavailable`, configured knowledge folders that do not exist now, and `mcp.unavailable_tools(cfg)`; then `runs.selection_notes` (unmapped domains and origins, listing and server warnings). With default config and no `mcp.servers_file`, the researcher's devtools tools always appear here, which is accurate.
- Table cells are escaped unless wrapped in `sections.Html`. `source_link` renders `<a>` only for http/https schemes (per `urlsplit`) and uses `geturl()` as href; other links are shown as text.

## Where the numbers come from

- Sessions: the run's Read steps (`done` read, `skipped`/`failed` with `steps.reason`, `pending` not reached), not `sessions_seen` (one row per copy; `last_run` moves).
- Split: a reader call key ending `#p2`.
- Patterns: `patterns.created_run`; distinct `observations.pattern_id` for the run.
- Tokens: `budget.tokens_used`; per backend/model: `budget.usage_by_backend`; "partly estimated" if any `usage_estimated = 1`.
- Knowledge: `knowledge_revisions.originating_run`, by kind under separate headings. Learning: the `learning` table, research findings in a "Researched, not observed" callout apart from observation ids (15.2).
- Skipped/failed sessions and rejections are tables of (state or what, reason, count), never one row per session or rejection. `reason_rule` replaces the parts of a reason that name one instance (quoted names, uuids, `#n`, `[n]`, hex ids, paths, file names, numbers of 3+ digits) with `…`, so reasons that differ only by entry id or token count share a row. The full reason stays in `steps.reason` and `rejections.reason`/`detail`. A run that hit the Read share had 107 identical skip rows and 37 rejection rows (one per entry id) before this.
- Cost and yield (`cost`, after statistics; left out when the run has no `calls` row): spend is `calls` grouped by `role` (tokens in + out, `seconds`), not by phase, because reader call keys carry a `#pN` suffix and probe calls have no step, so `calls.step_key` does not join `steps.key`. Yields: done Read steps, `observations.run`, knowledge items by `MIN(version)` of the run's revisions (1 = added, else changed), `changes.run` (all statuses = authored; `applied`). Each ratio is the whole dream's spend over one yield; zero yield shows `—`. No judgement; see `uplift-findings-efficacy.md`.
- Unmerged: other runs (started no later) with a branch and status `proposed`/`waiting` (copy of `review.UNMERGED`; `review` imports `run`). Withheld changes are never committed, so they are left out.
- Config changes: fnmatch on edit paths (`CONFIG_PATHS`): checks, restrictions, tool lists, `instructions/*`.
- Forgotten: all `sessions_seen` rows with `forgotten = 1`.

## Vendored style (`report/shell.py`)

- `CSS` is agentic-coding `scripts/review_html/css.py` verbatim at 5d07d2f7f31675709f57b35579f72058e846fa67 (css.py last changed 3a876e80, template.py e53d1935); no LICENSE in that repository. Extracted with `ast` and compared once. The string ends with `# noqa: E501` (ruff applies it to the whole multi-line string).
- `PAGE` is `template.py` reduced to top bar, title, card grid, TOC, `$sections`, footer; tables reuse the `findings` class.

## Not done

- 7.4 suggestions for external configuration have no store field.

## Complete with failed steps

A run stays `complete` when steps fail (4.7). `sections.cards` counts the run's
`failed` steps itself (not by parsing `runs.error`) and then shows the Outcome
card in the warning tone as "Completed with N failed step(s)"; a failed
`review` phase step adds that no knowledge was reviewed. The "Status" metric
above the cards still reads "Complete" (`ending(run)` is unchanged). In "Cost
and yield", a role none of whose calls recorded seconds (the probe) shows `—`
for its share of time.
