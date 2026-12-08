# Sessions, registration and forgetting

Covers `sessions.py` selection/recording/registration (tasks 6, 7) and the forgetting half of `knowledge.py`. The apsis client itself is in `foundation.md`.

## Selection (`sessions.select_sessions`)

- Listing rows are grouped into one interaction by correlation id (`thread_id`, else a Codex rollout's own session id, Q79). The content copy is the first row by `_CONTENT_RANK`: harness session, then `codex-exec` (no prompt), then the LM Studio log.
- Selection only reads the store and apsis; the Read step records what was read, so a dry run changes nothing.
- `sessions_seen.entries_read` is an index into `document.entries`, including unattributed LM Studio entries, which `SelectedSession.entries()` filters out afterwards.
- Migration v2 added `size_bytes`/`request_count` to `sessions_seen`, so an unchanged processed session is passed over without opening it. When the listing has neither value, the document is opened and an empty `entries()` drops it.
- Registered files (source `file`, id = resolved path) are re-read from disk on every selection (`_file_rows`); a missing or invalid file is reported as skipped.
- Whole corpus: `dream run --reread --sessions N` with N above the corpus size. `--reread` makes the selection explicit, so processed sessions are read from their start (and `failed` ones retried); `budget.sessions` (default 50) otherwise caps the newest-first walk. A session with any entry in the last `thresholds.recent_window_minutes` (default 60) is passed over, including the Claude Code session that starts the dream; lower the window in the config to include it. A dry run opens every candidate document: the 2026-11-26 whole corpus (7,356 sessions) took 28 minutes.
- LM Studio's server log is listed as one session per request or thread: 6,401 of those 7,356, mostly truncated copies of Codex-on-LM-Studio traffic. To leave it out, start with `APSIS_LMSTUDIO_LOG_DIR=` (empty) in the environment; the detached child inherits it, and the planner selects only once, so a resume does not need it. An empty `apsis.lmstudio_log_dir` in the config does not do this: dreaming then passes no flag and apsis uses its default directory. Sessions with observations that the listing no longer holds are marked `unavailable` until a later dream lists them again.
- `dream run` resumes an unfinished (`running`, `waiting`, `interrupted`) dream instead of starting a new one; a paused dream must be resumed to the end or `dream discard`ed before a different dream can start.
- `--project` takes one path, and there is no selector for a skill: a dream focused on a skill reads the projects where it was built or used. To find those, grep `~/.claude/projects/*/*.jsonl` for `<command-name>/<skill></command-name>` or `"skill":"<skill>"`.

## Reader text (`sessions.entry_text`)

- Tool results arrive from apsis as one string, with Claude Code screenshots inside as base64 JSON (`"source":{"data":"iVBOR…"}`). `entry_text` replaces every base64 run of 1000+ characters with `[dreaming: N characters of base64 omitted]` (Q156). Before this, the spadre session that ran `/present` sent the reader 7.4 MB of text, 7.0 MB of it tool results; now it sends 0.93 MB.
- A tool result over 4,200 characters keeps its first 3,000 and last 1,000 (`_shorten_result`, in `_block_text`), with `[dreaming: N characters of tool result omitted]` between; base64 is left out first. Text, thinking and tool calls are never shortened. Tool results were 88% of reader text in sampled sessions; the cap removed 44% of all reader text across 14 sessions. Unfixed findings are in `uplift-findings-reading.md`.
- To size a session the way the reader sees it, load it with `sessions.Apsis.from_config(config.load_config(home), home).session(source, id)` and sum `entry_text` bytes; divide by 3 for a token count that is safe to plan with (Q154). Run it from `~/.dreaming` under `uv run --project ~/repos/dreaming` to use the checkout.

## Recording

- `record_session` and `record_skipped` do not open a transaction: the Read step applies results and inserts follow-up steps in one transaction (design, Steps). `register_sessions` and `forget_session`/`restore_session` open their own with `store.transaction`, so never call them inside another transaction (a nested `BEGIN` fails).
- Every copy gets the interaction's attribution and its own listing size; only the content copy gets `entries_read` and `lens_versions`. Recording never touches `forgotten`.

## Registration (`sessions.register_sessions`, 14.8, 2.10)

- Every request is validated before anything is written. The `registrations` row stores only the correlation id the caller gave. Copy lookups use that id, or a derived one: the file document's correlation id, or a Codex session id.
- Idempotence tests compare `conn.total_changes`, which counts even a no-op `UPDATE`, so the "unchanged" path must not write anything.
- A late registration only turns `user_statement` observations into `tool_prompt` (except user-quote entries). It never promotes `tool_prompt` to `user_statement` for newly quoted entries, because the reader saw those entries as role `tool`. It sets `interactive = 0` and the workflow on `sessions_seen`, but does not re-derive project or domain for sessions already read (no config is passed in).

## Forgetting (`knowledge.py`, 2.11)

- `knowledge.COUNTED_OBSERVATIONS` is the single source for counts, rankings, rates, replay selection and any observation handed to a role. It drops `excluded` evidence and forgotten sessions at query time, so forgetting needs no derived state, and restore reverses it exactly.
- `session_copies` matches the named session, any row whose `thread_id` equals the id or the correlation id, and rows sharing the named row's `thread_id`. Forgetting through any copy marks all of them.
- `item_withheld`/`change_withheld` mean the counted supporting evidence fails 4.5/13.3 now, whatever the cause. An item resting only on a hedged user statement in fewer than `min_sessions` sessions is withheld even with nothing forgotten.
- A running dream re-checks the flag before each reader call (`observe.ReadPhase`). Reader and reviewer calls store `{"sessions": [[source, id], ...]}` as `calls.input_ref`; `_Selector` skips a dream call session whose input held a forgotten session (Q105). Other phases should use `observe.call_input_ref` for the same reason.
- `record_skipped(..., state="failed")` records a session whose reading failed (4.7); default selection passes over `failed` rows.

## Source availability (13.7, Q136)

- `Selection.listed` holds every listing row and readable registered file, selected or not. `sessions.mark_availability(conn, listed)` runs in the Read planner (never in a dry run) over sessions that have observations: unlisted → `unavailable`, listing `size_bytes`/`request_count` below the recorded value → `changed`, an `unavailable` one listed again → `available`. `changed` is only replaced by `unavailable`.
- The marker never affects counting; it is shown on evidence references in retrieval and carried by export/import.
- After an import, the new store's next dream marks imported evidence `unavailable` unless its own apsis lists those sessions.

## Oversized entries

- `sessions.split_entries` cuts an entry too large for one reader part into marked pieces (`_cut`), one piece to a part, all under the same location; before, only a prefix was read (23%% of sampled Codex text was never read, as Codex sessions arrive as about 3 huge entries).
- Quotes are verified against the whole source entry (`observe.source_entries`), so a quote from any piece passes; a quote spanning two pieces cannot be produced by a reader that sees one piece.
- A limit between pieces records the split entry's own index in `entries_read`, so the next dream re-reads that entry from its start.

## Year-wide dream, measured 2026-12-07

- `dream run --dry-run --since 2025-12-07 --sessions 1000` with `APSIS_LMSTUDIO_LOG_DIR=` selects 730 unread sessions in 79 project paths: 696 Codex, 27 Claude, 6 Copilot, 1 codex-exec. The earliest is 2026-05-22. The dry run takes about 2 minutes.
- Their reader text (`entry_text` bytes) is 22.4 MB, about 7.5M tokens at 3 bytes a token; the median session is 6.9 KB and the largest 363 KB, so none needs more than a few 200k-context parts.
- Only 30 Claude Code transcripts exist under `~/.claude/projects`, none older than 30 days: the owner deletes `~/.claude/projects/*` by hand to clear harness memory. A dream cannot read the deleted Claude sessions, so the surviving corpus over-represents Codex although most work is done in Claude Code.
- To confine changes to one repository, leave only that `[repositories.*]` table in the config: the reviewer may name any configured repository. Learning recommendations have no repository and appear only in the report.
- A new backend (`[backends.fable]`, `model = "fable"`) shows as `unprobed` in a dry run until `dream probe <name>` runs.
