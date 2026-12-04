# Adoption review findings (uplift, December 2026)

A time-boxed adversarial review of `adopt.py` and `author.py`. `review.py`, `research.py` and `effect.py` were not read.

## Fixed

- A lint or test command that rewrites tracked files made later checks pass on a tree that was not the merge commit; the untested commit was then merged and deployed. `_check` now refuses when tracked files changed (`tests/test_adopt.py::test_a_check_that_rewrites_tracked_files_keeps_the_branch_unmerged`).

## Unconfirmed suspicions (no test written), most serious first

1. A committed symlink to a directory outside the repository: `author.inside` checks the path text only, so the author's file tools could write through `link/x.md` to a file outside the work copy. `commit_change` would then reject the change (git sees no edit), but the outside file is already written.
2. `_git` passes the caller's environment. A dream started with `GIT_DIR`, `GIT_WORK_TREE` or `GIT_INDEX_FILE` set (for example from a git hook) would run its git commands against the wrong repository.
3. An exception after a merge (a `DreamingError` from a `check=True` git call in `_revert`, or `run_process` raising in `_deploy`) leaves `_merge_and_deploy` without rolling back the repositories already merged. The 9.15 resume path then reports them as merged and undeployed.
4. `_revert` returns early when a generate command fails, leaving the revert staged and uncommitted in the user's checkout. It is reported as needing manual recovery, but the checkout is dirty.
5. `_revert` stages with `git add -u`, so a file that a generate command newly creates during the revert is left untracked and out of the revert commit.
6. The `<repo>.checked` marker skips the declared-paths check when it names the change id. If a change id is retried after the marker was written (ids are deterministic per run and candidate), undeclared edits by the second author call would not be compared with the declared paths.
7. A model-written commit message may carry its own `Dreaming-Revert:` or `Dreaming-Change:` line; nothing strips them.

## Checked by reading and found sound

- Check failures by exit code, timeout and missing command (`sh` exits 127) all keep the branch unmerged.
- The checkout must be on the default branch, at the checked base, with no tracked changes and no untracked file in the merge's way; the merge is `--ff-only` to the tested commit.
- Evidence ids are checked against the ids given to the author and `knowledge.check_evidence` before a change is stored.
- Edit paths with `..`, absolute paths, backslashes and `.git` are rejected; commit messages go to git on stdin, not as arguments.
