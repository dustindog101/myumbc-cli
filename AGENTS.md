# AGENTS.md

## Agent Rules & Guidelines

### 1. Skill Synchronization
Any new feature, CLI command, option flag, or parser schema change **must update `.agents/skills/myumbc/SKILL.md` and `docs/CLI_REFERENCE.md` in the same commit**. Never ship a capability without documenting its operational recipe in the skill.

### 2. Git Workflow: Worktrees & Verification
- **Substantial Changes**: For complex refactors, new portal parsers, or substantial features, create and work inside a dedicated Git worktree (e.g. `git worktree add .worktrees/<feature-name> -b <feature-name>`).
- **Compatibility & Verification**: Before merging a worktree back into `main`, run the test suite (`python3 -m unittest discover -s tests`) and execute real CLI verification to ensure full compatibility.
- **Clean Up**: Remove the worktree upon completion (`git worktree remove .worktrees/<feature-name>`).

### 3. Commit and Push
- Create atomic, descriptive commits following Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`).
- Always push completed commits to the remote tracking branch (`git push origin <branch>`).

---

## Agent skills

### Issue tracker

GitHub issues via `gh` CLI (`dustindog101/myumbc-cli`). See `docs/agents/issue-tracker.md`.

### Triage labels

Default canonical triage roles (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context (`CONTEXT.md` and `docs/adr/` at repo root). See `docs/agents/domain.md`.
