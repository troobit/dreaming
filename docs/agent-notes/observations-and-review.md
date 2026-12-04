# Observations, knowledge rules and review

Tasks 15–19 of `specs/dreaming/tasks.md`: `redact.py`, `observe.py` (gate, Read steps, reader trial), `knowledge.py` (rules, `Reviser`, learning dispositions) and `review.py` (clustering, Review step). Decisions Q96–Q107.

## Observations (`observe.py`, `redact.py`)

- `gate(raw, entries, lenses)` is the whole program-side check, raising `errors.Rejected(reason)`: the entry must be in the part the reader saw, the lens must be one it was asked for, the quote must `verify` (whitespace-normalised substring) against the full entry text, and `user_statement` needs an entry presented as `user`. Only then is the quote redacted.
- Outcomes are downgraded to `unknown`, never rejected, when the cited entry is not the user's (`user_confirmed`) or does not hold a `tool_result` block or role `tool` (`check_confirmed`). Codex puts tool results inside assistant entries, so "check" is decided by block type, not role.
- Evidence ids hash (source, session, location, lens, lens version, redacted quote), matching the table's UNIQUE constraint, so `INSERT OR IGNORE` makes rereads idempotent.
- `redact` loops until a fixpoint; termination holds because every pattern needs a literal (`Bearer`, `://`, a keyword…) that `[redacted]` does not contain. The source module in agentic-coding has no licence file (Q107).

## Read steps (`observe.ReadPhase`)

- `plan(ctx)` is the run's planner: one Read step per selected session (input_ref = source, id, start, copies and attribution as JSON), one per unparseable session (input_ref carries `skipped`), then `review` depending on all of them. `run.wiring` uses it as the planner of a `dream` run. Before returning, it marks evidence availability from the listing (`sessions.mark_availability`, Q136) and stores `Selection.notes()` on `runs.selection_notes` (Q137), in one transaction.
- `prepare` re-opens the document from apsis (or the registered file) every time, including on resume, and rebuilds `SelectedSession` from the input_ref. Parts are calls `read:<hash>#p<n>`; a crash after a call reuses the stored answer.
- The forgotten flag is checked before the first part and before each later part; a forgotten session ends the step `skipped` with nothing stored.
- `run.Phase` gained an optional `failed(conn, step, reason)` hook that runs in the failure transaction; the Read phase uses it to record the session `failed` (4.7), so default selection passes it over and only an explicit reread retries it.

## Knowledge rules (`knowledge.py`)

- `judge` decides status from the evidence set only: contested when counted contradicting evidence exists and no explicit user statement settles it; active when `support_holds`; otherwise candidate. `split_evidence` moves `failed`-outcome observations cited for a `workflow` item into contradicting (13.3); learning items count only user statements (`item_support`).
- `Reviser` applies reviewer operations (and later feedback, task 21) inside the caller's transaction. It never trusts the model's status: it recomputes it, caps confidence (`confidence_cap`), accumulates evidence across revisions and writes an append-only revision with actor, base version, run, backend, model, lens and latest support date.
- A stale `base_version` or the revision cap marks the item `pending_reassessment` before raising `Rejected`; the step's transaction still commits, so the mark persists.
- "User-settled" means the current revision cites a counted asserted `user_statement`; contest, dismiss and supersede of such an item need a user statement too, and supersede always does.
- `scope_applies` and `retrieval_key` are the scope matching and ordering of retrieval (`api.py`, see `knowledge-api.md`).
- `COUNTED_OBSERVATIONS` leaves out imported evidence; `SHOWN_OBSERVATIONS` keeps it, for evidence references in retrieval.
- The `user` actor (feedback corrections) skips the confidence and revision caps, forces `active` unless dismissing, and makes the item user-settled (`corrected_by_user`).
- Ids for created records are `new_id(prefix, run, seed…)` hashes, so re-applying a stored answer after a crash creates the same rows.

## Review step (`review.py`)

- The deterministic pass runs in `prepare` but writes only in `apply`: `Reviewed.automatic` holds the exact-key assignments, applied even when no reviewer call is made.
- No call is made when there are no new clusters, no exact-key additions and no pending or revalidation items; the step finishes `done` with reason "nothing new to review".
- Existing patterns are ordered `(not due, -score, id)`; due means new evidence this run, an item pending reassessment or due for revalidation, or `boost_after_dreams` dreams since the last review. `last_reviewed_run` is set for shown and newly assigned patterns.
- Cluster refs are `<lens>/<key>`; the reviewer uses them in `assignments`, item `pattern` and candidate `pattern`. `_Applier.resolve` maps refs and merged pattern ids to live patterns.
- Candidate positions and signals are computed in `apply`, after assignments, from `knowledge.pattern_signals`, so new patterns rank too.
- Follow-up steps: `research:<question id>` (input_ref = question id) and `author:<candidate id>` depending on its research steps. Tests stand the research and author handlers in with `runkit.LocalPhase`; a real run gets them from `run.wiring`.
- Run records given to the reviewer are counts per earlier run (steps by phase and state, observations, rejections, candidates, changes); step reasons are left out because they can name sessions (2.11).

## Not yet done here

- Items pending reassessment show their latest feedback to the reviewer (`review._feedback`, 11.7).
- Before/after counts and re-candidacy (11.1, 11.2) live in `effect.py`; see `effect-measurement.md`. Each change in a pattern summary carries `effect` (None until applied), and `pattern_status` gives `recurring` when the latest applied change's pattern recurs.

## Tests

- `tests/dreamkit.py`: `ScriptedModel(answer)` parses the prompt's data block and answers per role; `dream(...)` runs Read and Review with local stand-ins for research and author.
- The review-level shuffle property passes even if `review.cluster` stops sorting, because `knowledge.counted_observations` orders rows by date and id; the cluster-level property in `test_read.py` is the one that catches an unsorted cluster.

## Key normalisation and repository names (Q150, Q151)

- `observe.normalise_key` lower-cases, strips the lens prefix (before folding, because lens ids contain hyphens), then reads `-`/`_` as spaces. Review re-normalises stored `patterns.key` when building `by_key`, so patterns created under the older rule still match; the oldest pattern (`created_at`, then id) wins a shared key, because ids are hashes. `review.cluster_ref` normalises the key part of a `lens/key` ref the reviewer returns (in `assign` and `resolve`), so hyphenated echoes and answers replayed from before Q150 still name the shown cluster.
- Synonyms (`extensive` vs `long`, `loaded` or not) are not merged by the program; only the reviewer's `pattern_merges` can do that.
- `roles.reviewer_input` puts `repositories` (sorted names, never paths) first in the data and in the sizing frame. `review.repository_name` maps a configured repository's path (after `expanduser`, trailing slash ignored by `Path`) to its name before `check_change`; anything else is rejected as before.

## Shortened entry ids (Q153)

- `observe.find_entry` resolves `entry_id` and `outcome_entry_id`: exact id first, then the only entry in the part whose id starts with the given id (at least `MIN_ID_PREFIX` = 8 characters) and continues with a non-alphanumeric character, so numbered ids (`item_1`, `item_10`) never match each other; an `outcome_entry_id` has no quote check, so a looser rule could invent a `user_confirmed` outcome. The stored observation uses the resolved entry, so `entry.location` and the evidence id are the full id.
- Why: the local 8-bit reader writes the first 8 characters of Claude UUID entry ids. In dream-20261124-113821-3cd2 that was all 28 "not in the part read" rejections.

## Lens wording (Q152)

- A lens that can match something present in every session (system prompts, AGENTS.md, skill listings) produces one observation per session and floods Review. `context-weight` version 2 asks for evidence of a cost instead; the report's inventory measures standing instruction size deterministically.
- To compare lens texts on the local model, `dream trial reader --backend lmstudio --instructions <dir>` with the same selection flags for both arms; `--json` gives totals only, so count observations per lens from the raw outputs.
- Instructions are read from the configured instructions repository's default branch (`~/repos/dreaming`, `main`), so a lens or role-prompt change takes effect only once merged there.
- A lens's `projects` list is matched per session by `Lens.applies`, which compares the session's absolute repository root exactly (`value in allowed`) and never expands `~`. `sessions.scope_lenses` does expand it, so a lens with `projects = ["~/repos/x"]` passes the scope filter but is never applied to any session. Use absolute paths, or leave the lens unrestricted and scope the dream with `--project` (as `repository-overlap` does). Found by reading the code on 2026-11-26; not fixed.
- The reader sees one session at a time, so overlap between repositories reaches Review only through references inside a session (copying, porting, "same as in X"). `repository-overlap` asks for exactly that; `dry` alone gives the reader no such evidence to quote.

## Redaction of `key`/`token` assignments

`redact.py` splits the assignment pattern in two. `secret|password|passwd|pwd`
followed by `=` or `:` always redacts the value. `key|token` redacts unless the
value is an integer of at most 7 digits, `true`/`false`/`none`/`null`, or a
function call (`name(`), so `max_token: 4096` and `token = estimate(text)`
stay quotable. Plural `tokens`/`keys` never matched (the keyword must sit
directly before the `=`/`:`). A short identifier value (`primary key: id`) is
still redacted on purpose: it cannot be told from a short secret. `scan.py`
reuses `redact`, so the public-commit scan loosened the same way. Quotes are
verified against the source before redaction (`observe.gate`), so redaction
never affects verification, only what is stored and shown.
