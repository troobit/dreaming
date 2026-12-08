# Piecemeal dreams: `dream .` in one repository

Findings and direction from 2026-12-07/08. Nothing here is built; the checks
were run against the installed `5495abc`. Backlog items 19–21 track the work.

## The loop this is for

Finish a piece of work in a repository, run `dream .`, and a few minutes later
have one short report and at most a few small commits on a `dream/<run>` branch
to accept or delete. Each dream is cheap enough to run after any session, and
each one leaves the next session slightly better: a rule added, a skill
corrected, a preference retained for `dream api` recall. Multi-repository and
whole-corpus dreams come later and are not needed for this.

The year-wide dream prepared on 2026-12-07 (730 sessions, about 10M tokens) is
the opposite shape and was not run. See `sessions.md` for its measurements.

## What already works

- `dream run --repo . --sessions 10` is most of `dream .`. In this repository
  its dry run took 2 seconds and listed 10 sessions. `--repo` resolves a
  subdirectory or linked worktree to the main checkout (`sessions.project_root`).
- Unread sessions and unreviewed observations carry over between dreams, and a
  read stopped by a limit keeps its finished parts (`uplift-findings-iterative.md`,
  `run-engine.md`).
- Each change is its own commit on `dream/<run>`, so a branch can be taken one
  commit at a time by hand.
- A Claude transcript can be kept outside `~/.claude`: `apsis -f shared-json -o
  <file> <transcript.jsonl>` writes a file that `sessions.read_session_file`
  accepts with its project and start time, and `dream api` `session.register`
  with `{"file": <path>}` makes every later selection read it.

## Smoke test, 2026-12-08

`uv run dream run --repo . --wait` in an isolated `DREAMING_HOME`, every role
on Haiku, 2 sessions, 300,000 tokens, 6 minutes, reserve 0.5, no repositories.
Run `dream-20261208-051007-5b68`: `complete`, exit 0, 3 steps, 4 calls all `ok`
on the first attempt, 1.1 minutes.

- The two sessions were real Claude work in this repository (243 and 174
  entries). Reading them took 117,231 and 79,714 tokens; the review 17,442;
  223,781 in all. Ten such sessions need about 1M tokens, more than the
  600,000 in the owner's config.
- 14 observations, 12 patterns, no change: no pattern reaches `min_sessions`
  (3) from 2 sessions in an empty store.
- The second read started with 117,231 of the 150,000 read share used and took
  the reads to 196,945. The share is checked before a call only.
- The installed `dream` launcher cannot be used with a new `DREAMING_HOME`: it
  runs `$DREAMING_HOME/current/bin/python`, which does not exist there. Use
  `uv run dream` from the checkout.

## What stops it giving a gain today

1. **The session just finished is skipped.** A session with an entry in the
   last `thresholds.recent_window_minutes` (60) is passed over. That is right
   for the session that starts the dream and wrong for the work it follows.
   Option: skip only the calling session, by id.
2. **"Last 10 sessions" is mostly subagent traffic.** Of the 10 selected here,
   3 were Claude sessions (243, 174 and 1 entries) and 7 were 3-entry Codex
   sessions started by tools. Selection counts every session alike. The listing
   carries each row's origin, so selection could count only interactive
   sessions toward N and read the tool-started ones linked to them.
3. **The evidence was being deleted.** `~/.claude/projects/*` was wiped by hand
   to clear harness memory, taking the transcripts with it. Only 30 Claude
   transcripts exist, all from the last 30 days, though most work is done in
   Claude Code. Decision (owner, 2026-12-08): delete only
   `~/.claude/projects/*/memory/`. Transcripts are not loaded into a new
   session; they serve `--resume`, `--continue` and dreaming. The archive in
   "What already works" is the fallback if transcripts must go too. A deleted
   source also blocks the replay gate, so its changes are held (`adoption.md`).
4. **A repository dream can only change configured repositories.** With the
   repository absent from `[repositories.*]` the reviewer proposes learning
   only. Since 2026-12-07 only `agentic-coding` is configured; the others are
   commented out in `~/.dreaming/config.toml` (backup
   `config.toml.bak-2026-12-07`), `auto_apply` is false, the reviewer is
   `fable, opus` and the author `opus, sonnet`. Open question: whether
   `dream .` targets the current repository, `agentic-coding` (where skills and
   rules live), or both.
5. **Nothing limits how much one dream changes.** `max_changes_per_pattern`
   (3) is the only cap. A small dream should author the top-ranked one to
   three candidates and leave the rest for the next.
6. **Adoption is per repository.** The first held change keeps every change in
   that repository unmerged. Fine while `auto_apply` is false; it matters once
   small dreams are trusted to merge.
7. **Candidates not authored are lost** (backlog 10), and newest-first
   selection never reaches the backlog (backlog 11). With item 5 this becomes
   the normal case, so carry-over has to come first.

## Checks `dream .` should make before starting

Each one is a case that today fails late or silently.

| Check | Why |
|---|---|
| The directory is in a git repository | the scope is the repository |
| No dream is unfinished | `dream run` resumes it with its old selection and ignores the new options |
| The target repository is configured and its default branch resolves | otherwise learning only, or the author defers |
| No earlier merge is undeployed there | `unfinished_adoption` blocks every later dream |
| Each role has a usable backend | an unprobed or unusable backend is found only mid-run |
| At least `min_sessions` (3) interactive sessions are selected | an inferred pattern needs 3 distinct sessions |
| The read share is at least 1.5 times the reader's context | one read call can otherwise spend the whole budget (`roles.read_budget_warning`) |

Then print the sessions, backends, budget and target in one screen, as the dry
run does, and start.

## Suggested order

1. Carry-over of unauthored candidates (backlog 10).
2. `dream .` with the checks above, interactive-session counting and the
   current-session rule (backlog 19).
3. A cap on changes authored per dream (backlog 20).
4. A session archive, only if transcripts are deleted again (backlog 21).
