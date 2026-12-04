# Adoption and the replay gate

Tasks 23–25 of `specs/dreaming/tasks.md`: `adopt.py` (work copies, commits, `AdoptPhase`, rollback, report commands), `scan.py` (public scan) and `replay.py` (`ReplayGate`). Tests: `tests/test_commit.py`, `tests/test_scan.py`, `tests/test_adopt.py`, `tests/test_replay.py`. Decisions Q121–Q124 and Decision 17.

## Adopt step (`adopt.AdoptPhase`)

- The `adopt` plan step adds one `adopt:<repo>+<repo>` step per linked group (`linked_groups`, union-find over `changes.depends_on`) that has a committed `proposed` change.
- `_preflight` checks one repository and stops at the first unmet condition, cheapest first: an earlier dream's undeployed merge (`unfinished_adoption`), `auto_apply`, lint/test configured (9.8), `held` (a currency or `external_input` change, 16.3/9.19), `unsupported` (a change whose support no longer meets 4.5/13.3 after a forget or dismissal, 2.11, Q139), `_replays`, `_check`, `_checkout`. The first reason becomes `changes.reason` for every change in the repository, and the whole linked group waits if any member does.
- `_check` builds `merge --no-ff` of the dream branch in a detached `<repo>.check` worktree and runs lint and test there. `_merge` is `merge --ff-only <tested sha>` in the user's checkout, so the deployed commit is the tested one.
- After every lint and test command passes, `_check` requires `git status --porcelain --untracked-files=no` to be empty in the check worktree. A check that rewrites tracked files (a fixing linter or formatter) would otherwise let later checks pass on a tree that is not the merge commit. Untracked output (caches, build files) is allowed.
- `adoption` rows (`checking … reverted`) are written before the work they name. Whether a merge happened is read from git (`is_ancestor`), not from the rows.
- One `AdoptPhase` instance serves one process. `merged_here` tells a merge it made from one made before an interruption; after an interruption it makes no further merges (9.15).

## What the user does by hand (9.13, 9.14, Q140)

- `detect_merges(conn, cfg, run_id, now)` runs at the start of each Review step, before `detect_reverts`. It only looks at other runs' `proposed`/`waiting` changes with a branch and commit, and skips repositories in that run's `merged_repositories` (the program's own 9.15 merges).
- In the default branch → `applied`, `applied_at` from `landed()`: the oldest commit of `git log --first-parent --ancestry-path <sha>..main`, unless its first parent is the change's commit (a fast-forward), in which case the change's own commit. Branch gone and not merged → `rejected` with `reverted_at = now`; currency changes are left to `currency._deleted_branches`.
- `detect_reverts` LEFT JOINs `adoption`, so hand merges have no `merged` row; it calls `landed()` to name their merge commit.
- Not handled: a dream interrupted after its merge (9.15) leaves `merged`/`deploying` as the repository's latest adoption, and `unfinished_adoption` then blocks every later dream there. Nothing records that the user ran the finish or undo commands.
- Test fixtures must cite real evidence: since Q139 a change whose evidence ids name no observation or file finding is `unsupported`. `tests/test_adopt.py::change` adds a file finding; `tests/test_replay.py::file_finding` does the same.

## Replay gate (`replay.ReplayGate`, 9.16–9.18)

- `adopt.replay_target(conn, cfg, change)`: `None` unless the change cites an observation row. Lens or role-prompt targets (`instructions/lenses.toml` → `reader`, `instructions/roles/<role>.md` → `<role>`) count only in the repository whose path equals `instructions.repo`. Otherwise, any skill/rule/`CLAUDE.md`/`AGENTS.md` path gives `opening`.
- `AdoptPhase(replay=None)` holds every replayable change ("no replayer is set up"). A real run gets `ReplayGate(instructions, snapshot_root, apsis)` from `run.wiring`.
- Sessions come from `knowledge.COUNTED_OBSERVATIONS` by the change's pattern or cited evidence, newest first. Forgotten, dismissed and imported evidence never appear. Each session's quotes go to the judge as `evidence`.
- Opening replays: `opening_prompt` is the first user entry. A block flagged `truncated`/`missing`/`incomplete`, or no user entry at all (Codex exec), makes the session unreplayable. The with-change instruction is `git show <commit_sha>:<path>` for each edited path, each under a `# <path>` heading.
- Reader replays use the latest `done` Read step for `observe.read_key(source, id)` from any run: its `input_ref`, the session reopened through `observe.open_session`, and the scope of the run that made it. The "with" prompts come from a temporary copy of `root` with the changed `instructions/` files written in.
- Every other role prompt is held: its inputs are not stored (Decision 17).
- Call keys are `<adopt step>#<change>:<source>:<session>:<without|with>:<n>` plus `…:judge`. A resumed step reuses stored answers, so it replays once per authoring. Keys must not depend on list position, because a session forgotten between crash and resume would shift positions.
- The judge is `instructions/roles/judge.md` + `schemas/judge.json`, called with role `reviewer`. `recurs_without` is `without == "recurs"` (unclear without does not count, Q123). The with-change `unclear` counts as recurrence in `verdict`.
- Held when: fewer than `replay_min_sessions` plans; remaining tokens < 2 × estimated prompt tokens; a `LimitReached` or `InputFailed` mid-replay; replayer calls on more than one backend; or `verdict` fails. A held change sets the reason on every change in the repository (9.17).
- `AdoptPhase.apply` writes `replays` rows in the step transaction. `report/sections._replay_note` renders them as association.

## Gotchas

- `observe.is_forgotten` takes copies as dicts with `source`, `id` and optional `thread_id`.
- `ScriptedModel` (tests/dreamkit.py) records `tools` per call; replay tests assert the replayer and judge get none.
