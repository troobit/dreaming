# Backlog

## Idea

- [ ] 1. Dreaming detection commands consuming dry's dedupe_scan.py --json, post-MVP (parked text in specs/dreaming/parked-detection-commands.md)
  - conversation, 2026-11-14

- [ ] 2. Dreaming review of dreaming's own backend and harness mix: compare outcomes across models, context sizes and fallbacks (later stage; see specs/dreaming Decision 16)

- [ ] 3. Dreaming efficacy and cost efficiency: the point of dreaming is to refine the process and manage cost by doing so, so a dream must be worth what it costs; judge each dream's benefit against its cost (cloud spend, local time) and stop or scale down when it does not pay off, since the money might do more running a stronger model such as Fable directly on the work (related: the Idea on dreaming's own backend mix, requirement 11, Q6)
  - conversation, 2026-11-25

- [ ] 4. Dreaming efficacy spec inputs: no price per token or backend is recorded, so cloud spend cannot be stated; `calls.step_key` does not join `steps.key`, so spend is grouped by role, not step; steps have no start or end time; nothing links a knowledge entry or change to the calls behind it or records later use (feeds the Idea on efficacy and cost efficiency)
  - docs/agent-notes/uplift-findings-efficacy.md, 2026-12-04

- [ ] 5. Dreaming: evaluate the uplift reader and reviewer prompts on a local model against the recorded counts (share of tool-prompt observations, user statements, entry-id rejections, distinct keys per pattern); lenses `output-styles` and `dry` produced no observations; researcher, author, judge and replayer prompts are unchanged for lack of real output
  - docs/agent-notes/uplift-findings-prompts.md, 2026-12-04

- [ ] 6. Dreaming reader text: tool call input is not capped (5% of sampled Codex text); Claude Code sessions not checked for ANSI escapes, reminder blocks and repeated results; `redact.py`, `scan.py` and the quote gate not reviewed
  - docs/agent-notes/uplift-findings-reading.md, 2026-12-04

- [ ] 7. Dreaming run records: probe calls record no seconds or model (shown as 0% of time while taking 26% of tokens in the smoke test); `run.log` times are local with no offset while `dream status` uses UTC; invalid-schema attempts are expensive on a slow local backend
  - docs/agent-notes/uplift-smoke-test.md, docs/agent-notes/uplift-findings-real-runs.md, 2026-12-04

- [ ] 18. Dreaming on a local reasoning model: no room is reserved for reasoning (a reviewer reply of 15,607 tokens against the 8,192 kept by `OUTPUT_SHARE`, prompt plus reply 40,003 in a 32,768 context); an attempt that fails late is retried at full cost on the same backend; compare the reader prompt on more than 4 sessions
  - docs/agent-notes/uplift-local-trial.md, 2026-12-05

## Needs Spec

- [ ] 8. Dreaming: run local and cloud models in one dream at the same time, each where it fits within a role (budget counting cloud spend, not local tokens; review/author reserve on wall-clock too; backend chosen by fit, e.g. very large sessions to a large-context cloud model, inputs sized per backend; concurrent calls across backends); reverses 4.8, the parallel non-goal, Q4, Q17, part of 1.2; dream-20261124-113821-3cd2: six 4+-part sessions took 74% of read tokens, 55% of read time
  - conversation, 2026-11-25 → spec: mixed-backend-routing

- [x] 9. Dreaming: split an entry larger than one reader part instead of cutting it to a prefix; 23% of the reader text of 14 sampled sessions is unread at 18,432-token parts, all of it from Codex sessions (about 3 entries each)
  - docs/agent-notes/uplift-findings-reading.md, 2026-12-04 → spec: reader-entry-splitting
  - done in df74cbe (2026-12-04): the entry is cut into marked pieces, one to a part

- [ ] 10. Dreaming: carry unfinished work to the next dream; candidates whose Author step was skipped are never picked up by a later dream, and a budget-exhausted dream is never resumed (1.6)
  - docs/agent-notes/uplift-findings-iterative.md, 2026-12-04 → spec: dream-carry-over

- [ ] 11. Dreaming: select sessions by size and token budget, not count alone (107 of 229 reads skipped in dream-20261124-113821-3cd2), and give the oldest unread sessions a share, since newest-first selection starves them in small dreams (1.3)
  - docs/agent-notes/uplift-findings-iterative.md, docs/agent-notes/uplift-findings-real-runs.md, 2026-12-04 → spec: budget-aware-selection

- [ ] 12. Dreaming: a failed review leaves the run `complete` with exit 0 (failed steps are now named on the run row, status and exit code unchanged), and a run that did nothing ends `partial` with 51 pending steps; decide the status and exit code for each
  - docs/agent-notes/uplift-findings-real-runs.md, 2026-12-04 → spec: run-outcome-status

- [ ] 13. Dreaming: a usage limit or LM Studio down at probe time drops the backend for the whole dream; a limit whose reset time cannot be read is a plain transport failure; timeouts cost twice the call timeout before the backend is dropped
  - docs/agent-notes/uplift-findings-backends.md, 2026-12-04 → spec: backend-recovery

- [ ] 14. Dreaming adoption safety, unconfirmed suspicions to test then fix: a committed symlink may let the author write outside the work copy; git commands inherit `GIT_DIR` and related variables; an exception after a merge leaves merged repositories without rollback; a revert can leave the checkout dirty or miss new files; the `.checked` marker may skip the declared-paths check on a retry; model-written commit trailers are not stripped
  - docs/agent-notes/uplift-findings-adoption.md, 2026-12-04 → spec: adoption-safety

- [ ] 15. Dreaming `dream api` and CLI surface: every op except `dream.start` ignores unknown fields; configuration is checked before the request, hiding request errors; `dream run --dry-run --tokens 0` did not return within 100 s; the example config omits several settings
  - docs/agent-notes/uplift-findings-surface.md, 2026-12-04 → spec: api-request-strictness

- [ ] 16. Dreaming backend process handling: `run_process` can hang after a timeout if a descendant leaves the process group; the Claude and Codex context-overflow wordings are from memory, not a live call
  - docs/agent-notes/uplift-findings-backends.md, 2026-12-04 → spec: backend-process-handling

- [ ] 19. Dreaming: `dream .` runs a small dream on the current repository after checking it can give a result (no unfinished dream, target repository configured, backends usable, at least `min_sessions` interactive sessions, read share above the reader's context); count only interactive sessions toward the session limit (7 of the last 10 sessions here were 3-entry tool-started Codex sessions) and skip only the calling session, not every session of the last hour; decide whether changes go to the current repository, agentic-coding or both
  - docs/agent-notes/piecemeal-dreams.md, conversation, 2026-12-08 → spec: dream-here

- [ ] 20. Dreaming: limit the changes one dream authors to the top-ranked few so each dream is small enough to review, and adopt per change instead of holding a whole repository for one held change; depends on item 10
  - docs/agent-notes/piecemeal-dreams.md, conversation, 2026-12-08 → spec: small-changes

- [ ] 21. Dreaming: keep session evidence when the harness's own transcripts are deleted; `apsis -f shared-json` plus `session.register` with a file already works by hand, a `SessionEnd` hook could do it; only 30 Claude transcripts survive on this machine; lower priority since the owner now deletes only `~/.claude/projects/*/memory/`
  - docs/agent-notes/piecemeal-dreams.md, conversation, 2026-12-08 → spec: session-archive

## Outstanding

- [ ] 17. dry: 13 tasks outstanding, 8 blocked
  - specs/dry/tasks.md, 2026-11-25 → run: /next-task
