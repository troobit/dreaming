# Prompt uplift findings

A review of `instructions/roles/` against what recorded dreams produced (five
runs, all on one local LM Studio model: 224 reader calls, 3 reviewer calls,
259 stored observations, 79 rejections, 2 knowledge items; no candidates,
research or authored changes survived, so researcher and author prompts have
no real output to judge yet). Counts only; the content is private.

## Observed weaknesses and what changed

| Weakness | Evidence | Change |
|---|---|---|
| Standing instructions recorded as session observations | 156 of 259 observations are `tool_prompt`; most quote AGENTS.md or system-prompt text, including "preferences" lifted from an instruction file | `reader.md`: new "What is worth recording" section says standing instructions are already written down and are not a preference or workflow |
| The user's own words are rare | 15 of 259 are `user_statement`; 1 `user_confirmed`, 6 `failed` outcomes | `reader.md`: read `user` entries first, a correction or pushback is the most valuable thing; a quote the user rejects or undoes has outcome `failed` |
| Shortened entry ids | 31 rejections "entry <8 chars> is not in the part read": the model cut UUIDs to a prefix | `reader.md`: `entry_id` is copied in full, with the consequence stated |
| Quotes that do not match | 48 rejections | `reader.md`: choose words that state the point themselves (no new rule beyond exact copy, which was already there) |
| Fragmented `pattern_key` | 176 distinct keys for 259 observations; only 21 recur across sessions; one pattern appears under at least 10 wordings | `reader.md`: three to six words, spaces, name the general habit, reuse the key within a part, and why (grouping across sessions). `reviewer.md`: clusters whose keys word the same thing differently are one pattern |
| Knowledge built on instruction-file presence | 1 of 2 items is a `high` confidence item resting on `tool_prompt` evidence repeated in every session | `reviewer.md`: a `tool_prompt` quote is not what the user did or wants; do not restate standing instructions or count their recurrence as support |
| Knowledge that is not actionable | Both items describe a state of the project rather than something a tool should do next time | `reviewer.md`: states what good knowledge is; one task's details are not durable knowledge |
| `confidence_basis` and `reason` misused | Basis lists session ids rather than counts; a reason quotes the user | `reviewer.md`: counts not ids; write in your own words |
| Candidates not concrete | The one candidate proposed was rejected (repository given as a path); none reached an author | `reviewer.md`: a change is one small edit, naming the file or section and what it should say |

## Not a prompt problem (for the owners of `src/`)

- All 7 `invalid` calls (5 reader, 2 reviewer of 3) were valid-looking JSON
  wrapped in a Markdown code fence inside a JSON string, failing with
  "expected object". The prompt already says "one JSON object and nothing
  else" (`roles.py`); stripping a fence before parsing would recover these.
- 2 reader calls failed because the input exceeded the loaded context (later
  fixed by Q154/Q155).

## Not done

- Lenses were not changed (a version bump makes every session be read
  again). `output-styles` and `dry` are worded as questions rather than
  things to quote, and produced no observations; `context-weight` v2 already
  addresses the largest noise source but the stored observations predate it.
- `researcher.md`, `author.md`, `judge.md`, `replayer.md` and all schemas are
  unchanged: no real output exists to judge them against.
- The changes are untested against a model; the next local dream should be
  compared on the counts above (share of `tool_prompt`, `user_statement`
  count, entry-id rejections, distinct keys per observation).
