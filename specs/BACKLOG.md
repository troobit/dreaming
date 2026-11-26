# Backlog

## Idea

- [ ] 1. Dreaming detection commands consuming dry's dedupe_scan.py --json, post-MVP (parked text in specs/dreaming/parked-detection-commands.md)
  - conversation, 2026-11-14

- [ ] 2. Dreaming review of dreaming's own backend and harness mix: compare outcomes across models, context sizes and fallbacks (later stage; see specs/dreaming Decision 16)

- [ ] 3. Dreaming efficacy and cost efficiency: the point of dreaming is to refine the process and manage cost by doing so, so a dream must be worth what it costs; judge each dream's benefit against its cost (cloud spend, local time) and stop or scale down when it does not pay off, since the money might do more running a stronger model such as Fable directly on the work (related: the Idea on dreaming's own backend mix, requirement 11, Q6)
  - conversation, 2026-11-25

## Needs Spec

- [ ] 4. Dreaming: run local and cloud models in one dream at the same time, each where it fits within a role (budget counting cloud spend, not local tokens; review/author reserve on wall-clock too; backend chosen by fit, e.g. very large sessions to a large-context cloud model, inputs sized per backend; concurrent calls across backends); reverses 4.8, the parallel non-goal, Q4, Q17, part of 1.2; dream-20261124-113821-3cd2: six 4+-part sessions took 74% of read tokens, 55% of read time
  - conversation, 2026-11-25 → spec: mixed-backend-routing

## Outstanding

- [ ] 5. dry: 13 tasks outstanding, 8 blocked
  - specs/dry/tasks.md, 2026-11-25 → run: /next-task
