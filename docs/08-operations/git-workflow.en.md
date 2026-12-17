# Git Workflow

## Branch naming

- `feature/<name>` — new functionality.
- `fix/<name>` — bug fix.
- `refactor/<name>` — internal restructuring.
- `test/<name>` — test-only changes.
- `docs/<name>` — documentation.
- `chore/<name>` — maintenance/configuration.

Do not keep a static list of branches in documentation; the live repository is authoritative.

## Recommended workflow

1. Start from an up-to-date `main` with a clean working tree.
2. Create one focused branch per task.
3. Keep unrelated code and documentation changes in separate commits when possible.
4. Run relevant checks and tests.
5. Update both Persian and English documentation where paired files exist.
6. Review `git diff --check`, `git status`, and the final commit list.
7. Push the branch, then merge to `main` using the repository's agreed review process.

## Conventional Commits

```text
feat(catalog): add menu item availability filter
fix(auth): preserve customer session between orders
docs(api): align documented endpoints with Django URLs
test(payments): cover duplicate callback handling
chore(ci): add backend and frontend checks
```

## Closing GitHub issues

A commit or merge message can include a closing keyword, for example:

```text
fix: preserve customer session - Closes #1
```

GitHub closes the referenced issue when the commit/merge containing that keyword reaches the repository's default branch. A keyword pushed only to a feature branch does not close it yet. Use a valid issue number in the same repository (or an explicitly qualified repository reference).

## Safety

- Never stage `.env`, `.env.docker`, credentials, OTP values or uploaded customer data.
- Review `git diff --cached` before every commit.
- Do not force-push shared branches unless explicitly coordinated.
