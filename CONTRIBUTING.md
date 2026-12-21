# Contributing to QuizHub

## Workflow rules

- Never push directly to `main`. Create a branch, open a pull request, and have a teammate review it.
- A pull request must pass CI before it is merged.
- Merge pull requests with **Create a merge commit** so individual commits remain visible.
- Review rotation:
  - B reviews A's pull requests.
  - C reviews B's pull requests.
  - A reviews C's pull requests.
- A review means reading the diff and, for anything non-trivial, running the branch.
- Review requested pull requests within one working day.
- Edit another member's file only through a pull request that the file owner reviews.
- Never commit `.venv/`, `*.db`, `.env`, or any secret.
- Keep one logical change per commit.

## Branch names

Use a short, descriptive branch name with one of these prefixes:

```text
feature/
test/
docs/
ci/
cd/
docker/
deploy/
content/
chore/
fix/
```

Examples:

```text
feature/home-stats
test/db-and-auth
docs/deployment-notes
fix/auth-nickname
```

## Commit format

Use this format:

```text
type(scope): short summary
```

Allowed types:

```text
feat
fix
test
docs
ci
build
chore
refactor
revert
```

Examples:

```text
feat(auth): reject existing nicknames
test(auth): cover duplicate nickname entry
docs(readme): add monitoring instructions
```

## Pull request process

1. Create a branch from the latest `main`.
2. Make one logical change and add tests for every feature.
3. Run the tests locally before pushing.
4. Push the branch and open a pull request into `main`.
5. Ask the assigned teammate to review the pull request.
6. Fix requested changes and push new commits to the same branch.
7. Wait for green CI.
8. Merge with **Create a merge commit**.

Do not merge a pull request with failing checks.

## Code rules

- Keep sibling modules importable with flat imports such as `import db` and `from auth import login_required`.
- Keep the Flask object named `app` in `src/app.py`.
- Never send correct-answer fields to the browser before grading.
- Keep private pages protected with `@login_required`.
- Perform grading and authorization checks on the server.
- Do not add libraries beyond Flask and pytest.
- Read configuration from environment variables:
  - `SECRET_KEY`
  - `QUIZ_DB_PATH`
  - `PORT`
- Run tests with temporary databases; do not rely on a committed database file.

## Daily Git loop

Start from the latest `main`:

```powershell
git switch main
git pull
git switch -c feature/short-name
```

After editing:

```powershell
python -m pytest -v
git status
git add <the-files-you-changed>
git commit -m "feat(scope): short summary"
git push -u origin feature/short-name
```

Open a pull request on GitHub, request the assigned review, wait for green CI, and merge with **Create a merge commit**.

After the pull request is merged:

```powershell
git switch main
git pull
git branch -d feature/short-name
```
