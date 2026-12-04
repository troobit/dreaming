# Surface findings not fixed (December 2026)

Found by running every `dream` subcommand and `dream api` op against an empty home.

1. `dream run --dry-run --tokens 0` on an empty home did not return within 100 s, while a plain `--dry-run` returned at once. Not investigated (run/budget code); it may be a hang on a zero budget.
2. Every `dream api` op except `dream.start` ignores unknown top-level fields, so a request nested under `params`, or a misspelt option such as `limt`, is silently read as defaults.
3. `dream api` checks configuration before the request: `dream.start` with a bad field reports `invalid_config` (`instructions.repo` is required) on an unconfigured home instead of the request error.
4. `instructions/config.example.toml` does not mention `[ranking]`, `[classification]`, `[origins]`, `knowledge_folders`, `report.open_browser`, `apsis.command`, `apsis.codex_exec_dirs`, `apsis.lmstudio_log_dir`, backend `release_date` and most `[thresholds]` keys that `dream config` prints. Every key in the example is accepted by the code.

## `dream run --dry-run --tokens 0` (budget flags below 1)

- `--sessions`, `--tokens` and `--minutes` below 1 are refused in `cli._overrides`
  with `--<flag> must be at least 1`, exit 2. Config validation still accepts 0
  (`must be a non-negative number`); only the per-run flags are stricter.
- The reported hang is not keyed on the zero. With `DREAMING_HOME` at an empty
  temp home but the real `HOME`, plain `dream run --dry-run` also failed to
  return within 25 s, and `--tokens 0` printed the Read-share warning before
  stalling. The slow part comes after the budget is resolved (session selection
  over the real session logs, or the backend `--version` checks); not traced.
  Tests set both `HOME` and `DREAMING_HOME` to temp dirs and return at once.
