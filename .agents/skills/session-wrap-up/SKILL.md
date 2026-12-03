---
name: session-wrap-up
description: >-
  Use this skill when the user finishes a work session and asks to wrap up,
  record development history, update active state and roadmap progress, and
  commit/push changes to GitHub.
---

# Session Wrap-Up Workflow

Execute the following steps in order at the end of a work session.

## 1. Update Development History (`docs/devLog.md`)

1. Read `docs/devLog.md` completely so no existing entries are lost.
2. Preserve all prior entries untouched and append a new dated section at the end of the file:
   ```markdown
   ## YYYY-MM-DD - <Concise Session Summary>

   ### Completed
   - ...

   ### Key Decisions / Notes
   - ...

   ### Verification
   - ...
   ```
3. Only record verified file paths, implemented behavior, and observed test/command results from the current session.

## 2. Overwrite Active Session State (`ai_docs/active_state.md`)

Overwrite `ai_docs/active_state.md` with a concise snapshot for the next session:
```markdown
# Active State

- **Last Updated**: YYYY-MM-DD HH:MM (KST)
- **Current Phase**: <e.g., Phase 1 Complete / Phase 2 Ready>

## Completed in Last Session
- ...

## Next Steps
- ...

## Open Issues / Blockers
- None (or list specific items)
```

## 3. Update Execution Roadmap (`ai_docs/project_execution_roadmap.md`)

1. Read `ai_docs/project_execution_roadmap.md`.
2. If the roadmap scope did not change, update progress conservatively by marking completed phases/subtasks with checkboxes (`- [x]` / `- [ ]`) without altering existing descriptions.
3. If the roadmap changed during the session, update only the affected phase or items minimally.

## 4. Git Commit & Push

Target remote repository: `https://github.com/martinchoi85-lang/my-life-logger.git`
Target branch: `main`

1. Check git remote and branch configuration:
   ```powershell
   git remote -v
   git branch --show-current
   ```
   - If `origin` is not configured, add it:
     `git remote add origin https://github.com/martinchoi85-lang/my-life-logger.git`
   - If `origin` points to a different URL, stop and warn the user before pushing.
   - Ensure the active branch is `main` (`git checkout main` or `git branch -M main` if renaming from an uninitialized default branch).
2. Inspect working tree status:
   ```powershell
   git status
   ```
   - Verify `.env`, local uploads (`backend/uploads/*` except `.gitkeep`), and sensitive files are NOT tracked or staged.
3. Stage changes, commit with a concise descriptive message, and push to `origin/main`:
   ```powershell
   git add -A
   git status
   git commit -m "<type>: <concise summary of session work>"
   git push -u origin main
   ```
   - Never force-push (`--force`).
   - If `git push` fails due to authentication, permissions, or remote divergence, stop and report the exact error to the user.

## Verification Checklist

- [ ] `docs/devLog.md` retains all previous logs and appends today's session entry.
- [ ] `ai_docs/active_state.md` reflects the exact current state and next steps.
- [ ] `ai_docs/project_execution_roadmap.md` accurately marks completed work.
- [ ] `git status` shows a clean working tree (excluding ignored files like `.env`) and `git push` succeeded without force-push.

