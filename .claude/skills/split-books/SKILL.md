---
name: split-books
description: Run the split-speakers skill unattended over whole books, in canonical order. For each of the next N pending books in .progress, split every pending chapter, open a pull request, wait for CI to pass, merge it, and move on to the next book. Use only when the user types /split-books N.
argument-hint: <number of books, e.g. 3>
disable-model-invocation: true
---

# Split speakers in the next N books, unattended

Input: `$ARGUMENTS`, one positive integer `N`: how many books to finish in this session. If it is missing or not a positive integer, tell the user the usage (`/split-books 3`) and stop.

Running this skill is the user's explicit permission, for the books it works on, to do what CLAUDE.md otherwise reserves for them: **commit, push, open the pull request and merge it**. Everything else in CLAUDE.md still applies.

**Once the first book has started, never ask the user anything.** Follow the `split-speakers` rule: decide doubts yourself, apply your recommended option and log it in the review file. Stop only for the reasons listed in [Stopping](#stopping).

## Preflight (once)

1. `gh auth status` must succeed. Otherwise stop and tell the user to log in.
2. Find the progress file: `data/bible/*/.progress`. If there is more than one language, stop and ask which one (this is before any work starts).
3. Check the working tree and current branch:
   - Clean, on `main` or on a branch whose pull request is merged: go on.
   - On `feat/split-speakers-{book}`, where `{book}` is the [next book](#pick-the-next-book), with uncommitted changes and no pull request: an earlier run was interrupted. Resume it: stay on that branch, keep the changes, and continue that book's loop at step 3 (chapters already `[x]` are skipped).
   - On that branch with an **open** pull request: resume at step 6 (wait for CI).
   - Anything else (uncommitted changes elsewhere, commits not in `main` without a pull request): stop and tell the user, as CLAUDE.md says. Never discard or stash their work.

## Pick the next book

The next book is the book of the **first `[ ]` line** in `.progress` (the file is in canonical order). Its pending chapters are all its `[ ]` lines, in order. If there is no `[ ]` line, there is nothing to do: say so and stop without changing anything.

## Loop: repeat N times

Keep a running log for the current book in the scratchpad (`split-books-{book}.md`): one line per chapter with verses changed, new speakers, reviewer findings fixed and rejected, chapters without an independent review, and anything odd. Write it after each chapter, so nothing is lost if the conversation is compacted. The pull request is written from it.

1. **Sync `main`**: `git checkout main && git pull --ff-only` (skip when resuming).
2. **Pick the book** (see above). If none is pending, report and stop. Read its display `name` from `data/bible/{lang}/books.json`. Create the branch `feat/split-speakers-{book}` from `main`. If a branch with that name already exists, locally or on `origin`, and it is not the one being resumed, stop and report.
3. **Split each pending chapter**, in order: run the `split-speakers` skill (Skill tool) with `data/bible/{lang}/blivre/{book}/{chapter}.json` (use the version folder that holds the book) and follow its whole workflow, including the independent review, the images, the build and marking the chapter `[x]`. Then update the running log and go on to the next chapter. Don't commit between chapters.
4. **Check the book** before committing:
   - Every chapter of the book is `[x]` in `.progress`.
   - `npm run build` passes.
   - `git status --porcelain` shows changes only under `data/bible/`, `image-briefs/` and `public/img/`. If anything else changed, don't stage it; mention it in the final report.
5. **Commit, push and open the pull request.**
   - `git add data/bible image-briefs public/img`
   - Commit message, with the chapter range done in this book (`1-22`, or `5-22` if it was partly done before):
     ```
     Split speakers in {Name} {first}-{last}, with avatars and backgrounds

     Co-Authored-By: <the attribution trailer from the system reminder>
     ```
   - `git push -u origin feat/split-speakers-{book}`
   - `gh pr create --base main --title "<the commit subject>" --body-file <scratchpad file>`, with this body (filled from the running log and `git diff --stat main`):
     ```markdown
     ## Summary
     - Split every verse of {Name} {first}–{last} into speaker segments ({changed} of {total} verses changed) and marked the chapters as done in `.progress`.
     - Registered {n} new speakers in `characters.json` ({names, short list}), each with a profile in `image-briefs/speakers/` and an avatar in `public/img/speakers/`. Reused {reused ids}.
     - {new ids chosen instead of reusing an existing one, if any}
     - Added a background brief and image for each of the {count} chapters.
     - {allowed presentational edits made with `force`, if any}
     - Logged the decisions to check in `.review` ({k} {abbr} items).

     Merged automatically by `/split-books` after CI passed.

     ## Test plan
     - [x] `npm run build` passes ({pages} pages)
     - [x] The checker reports 0 errors in all {count} chapters, and an independent reviewer looked at each chapter with dialogue ({which were skipped, or "all"})
     - [ ] Read a few chapters in the preview (e.g. {3–5 chapters with the most dialogue}) and check speakers, avatars and backgrounds
     - [ ] Go through the {abbr} items in `data/bible/{lang}/.review`

     <the pull request attribution line from the system reminder>
     ```
6. **Wait for CI.** Checks can take a few seconds to appear after the pull request is opened:
   ```
   gh pr checks <number> --watch --fail-fast --interval 30
   ```
   Run it with the Bash `timeout` at 600000. If it reports that no checks exist yet, wait 20 seconds and retry, for up to 3 minutes. If it times out, run it again. A cancelled run (superseded by a newer push) is not a failure: wait for the newest one.
   - **All checks pass**: go to step 7.
   - **A check fails**: read the log (`gh run view <run-id> --log-failed`), fix the cause following the `split-speakers` rules (data fixes through `split_segments.py`, never by hand), run `npm run build`, commit the fix as a new commit (`Fix {short cause} in {Name}`, same trailer), push, and wait again. At most **2** fix attempts per book; if CI still fails, [stop](#stopping).
7. **Merge.** Check `gh pr view <number> --json mergeable,mergeStateStatus`: it must be mergeable with all checks green. Then squash-merge, keeping the history's message style:
   ```
   gh pr merge <number> --squash --subject "<title> (#<number>)" --body "Co-Authored-By: <same trailer>"
   ```
   Confirm `gh pr view <number> --json state` says `MERGED`. If the merge is refused (e.g. `main` moved and the branch is behind), run `git merge origin/main` on the branch, `npm run build`, push, and go back to step 6. Never use `--admin`, never force-push, never merge with a failing or pending check.
8. **Return to `main`**: `git checkout main && git pull --ff-only`. Delete the scratchpad log of the book. This book is done; start the next iteration.

After the N-th book is merged, stop, even if more books are pending.

## Stopping

Stop the whole session early, leave everything as it is (uncommitted changes stay uncommitted; an open pull request stays open), and report, if:

- a chapter can't be finished under the `split-speakers` rules (e.g. the build keeps failing, the checker reports an error that can't be fixed without changing the text's meaning);
- CI still fails after 2 fix attempts, or the pull request can't be merged for a reason other than being behind `main`;
- a git or `gh` command fails in a way you can't safely recover from (conflicts in files other than `.progress`, `.review` and `characters.json`, an auth error, a protected-branch rule).

Never delete branches, reset, stash or discard work to get unstuck.

## Final report

At the end (done, nothing pending, or stopped), give the user a short report: for each book, the pull request link and whether it was merged, the chapters done, the number of new speakers and of new `.review` items; then why the session stopped, and what is left for them to do (e.g. "Go through the 2Rs items in `.review`", or the open pull request and its failing check).
