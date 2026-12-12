---
name: session-handoff
description: Use at the end of a session or when context is getting full. Verifies the repo, updates docs/dev/STATE.md, commits locally, and writes a ready-to-paste prompt for a fresh session. Never pushes without the maintainer's explicit approval.
---

# Session Handoff

Goal: leave the repo so a new session with an empty context window can continue from the repo alone.

Rules: verify real state with commands, never assume. Keep docs short and factual. Never commit secrets. Follow CLAUDE.md: tracked files stay installation-independent (D-036), nothing is pushed or published without explicit maintainer approval (D-020), one logical change per commit, English only.

## 1. Inspect real state
Run `git status`, `git branch --show-current`, `git remote -v`, `git log --oneline -10`. Note what is pushed, merged and tagged, and what is not.

## 2. Verify the work
Run `make check` (ruff, mypy, pytest, docs-check, card tests). Add `make dev-smoke` only if the work touched runtime behavior and Docker is available. Record the actual results. Do not claim passing without running; document anything failing or unrun as such.

## 3. Update documentation
Update existing files, never create a duplicate handoff file.
- `docs/dev/STATE.md`: add a dated entry under "Where we are" (branch, base commit, what changed, decision numbers, checks run with counts, pushed/merged/tagged status), and refresh the header line. Keep the style of the existing entries.
- Decisions go to `docs/DECISIONS.md` immediately; out-of-scope items to `docs/OPEN_QUESTIONS.md`.
- Phase list in `CLAUDE.md`, `CHANGELOG.md` and `README.md` only if they changed. Respect `.claude/rules/docs-style.md`.
- Flag blast radius in the entry: restart needed, notification path touched, changes what a dashboard shows.
- No references to the conversation ("as discussed"). A reader with zero context must understand it.

## 4. Commit locally
- Check `git diff` and `.gitignore` for secrets, hosts, device names, household details; exclude them (local-only material goes to `.private/` or `.claude/local/`).
- Commit in logical chunks (code first, docs last), with the repo's message style.
- Do not push, tag, merge or publish. Report that these wait for the maintainer, and list what would be pushed.
- Verify `git status` is clean and report branch and HEAD hash.

## 5. Ask about the next-session prompt
Build options from "Next plan" in `docs/dev/STATE.md`, `docs/OPEN_QUESTIONS.md` and the phase list. Call AskUserQuestion once with two questions:
1. "Write a prompt for the new session?" Yes / No.
2. "Which task should the next session start with?" The top 3 to 4 options, recommended first.
If 1 is No, finish with the summary only.

## 6. Write the new-session prompt (if yes)
One code block, self-contained and short:

```
Repo: /Users/fcos/ha-heads-up, branch <branch>, HEAD <hash> (local; <pushed or not>).
First read CLAUDE.md and docs/dev/STATE.md, then run `make check` to confirm the baseline.
Task: <chosen task, 1-3 sentences>
Acceptance: <testable criteria>
Constraints: one phase per approval; no push or publish without my approval; <files not to touch>.
When done: update docs/dev/STATE.md, commit locally, stop and wait (use the session-handoff skill).
```

## 7. Final reply
Two or three lines: what was committed (branch, hash), what is not pushed, check results, and the prompt block if requested. No recap of steps.
