# QuizHub

A quiz platform built with Flask and SQLite.

![Python CI](https://github.com/ParvinSalahov/SE_FINAL/actions/workflows/ci.yml/badge.svg)

## Team

| Member | GitHub user | Responsibility |
|---|---|---|
| A | ParvinSalahov | Backend, database, authentication, Docker, health/version |
| B | MahammadMaga | Quiz engine, routes, leaderboard/history, CD, logging |
| C | mutallimov7 | Templates/CSS, tests, CI, Render, rollback |

## Live site

https://quizzard-mep.onrender.com

QuizHub is hosted on Render. See [Deployment](#deployment) for configuration and free-plan limitations.

To check the live site from the repository root:

```bash
BASE_URL=https://quizzard-mep.onrender.com ./scripts/smoke_test.sh
```

## Repository structure

```text
src/
  app.py
  auth.py
  db.py
  quiz.py
  results.py
  schema.sql
  data/
  templates/
  static/
tests/
.github/workflows/
Dockerfile
requirements.txt
README.md
```

## Run locally

Run these commands from the repository root, which contains `src/` and `tests/`.

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.app
```

Open:

```text
http://127.0.0.1:5000
```

Stop the server with `Ctrl+C`.

If PowerShell cannot activate the virtual environment, run the app directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.app
```

## Run the tests

```powershell
python -m pytest -v
```

The tests use temporary SQLite databases, so they do not modify a real `quiz.db` file.

## Docker configuration

| Variable | Default | Description |
|---|---|---|
| `PORT` | `5000` | Port the application listens on. Render provides this automatically. |
| `SECRET_KEY` | `dev-only-change-me` | Flask session-signing key. Set a strong private value in production. |
| `QUIZ_DB_PATH` | `src/quiz.db` locally; `/app/quiz.db` in Docker | SQLite database path. |
| `GIT_SHA` | `unknown` | Revision embedded in the Docker image. |
| `RENDER_GIT_COMMIT` | Set by Render | Runtime commit revision. `/version` uses this before `GIT_SHA`. |

Build and run the Docker image:

```powershell
docker build -t quizhub:latest .
docker run --rm -p 5000:5000 quizhub:latest
```

Open:

```text
http://localhost:5000
```

## Delivery

- A merge to `main` starts the GitHub Actions CI workflow.
- CI installs dependencies and runs pytest.
- The CD workflow builds and publishes the Docker image to GitHub Container Registry.
- Each image receives a `latest` tag and a commit-SHA tag.
- Render deploys the repository's Dockerfile independently of GHCR.

Pipeline:

```text
commit -> PR -> CI (pytest) -> merge -> CD (GHCR image) -> Render -> live site
```

Package page:

https://github.com/ParvinSalahov/SE_FINAL/pkgs/container/se_final

Pull and run the latest published image:

```powershell
docker pull ghcr.io/parvinsalahov/se_final:latest
docker run --rm -p 5000:5000 ghcr.io/parvinsalahov/se_final:latest
```

## Docker troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Port 5000 is already in use | Another process uses the host port | Use `-p 5001:5000` and open `http://localhost:5001` |
| The container shows old code | The image was not rebuilt | Run `docker build -t quizhub:latest .` again |
| The container exits immediately | Import or startup error | Run `docker logs <container-id>` |
| The browser cannot reach the container | Port mapping is missing | Use `-p 5000:5000` |
| Old players or scores appear | A local database was copied into the image | Ensure `*.db` is excluded by `.dockerignore` |

Useful commands:

```powershell
docker ps
docker ps -a
docker logs <container-id>
docker stop <container-id>
docker image ls
```

## Data persistence demo

The database is created on the first request and seeded from `src/data/*.json`.

Without a volume, player and attempt data remains only in the container's writable layer. With a named volume, it survives container removal and recreation.

```powershell
docker run --rm -p 5000:5000 -v quizdata:/data -e QUIZ_DB_PATH=/data/quiz.db quizhub:latest
```

## Deployment

QuizHub runs on Render as a Docker web service connected to the `main` branch. Auto-Deploy is enabled so merges to `main` deploy automatically.

Render supplies `PORT`, and the app listens on that port. Set `SECRET_KEY` in the Render service environment settings; never commit its actual value.

### Free-plan limitations

Render's free service can spin down after 15 minutes without traffic. The first request after idle can take about a minute while the service starts.

The service uses a local SQLite database on an ephemeral filesystem. Player records, attempts, and scores are lost when the service restarts, redeploys, or spins down. Quiz topics and questions are seeded again from JSON, but player history and leaderboard scores do not return.

## Monitoring

The UptimeRobot monitor is named **QuizHub live**.

- URL: `https://quizzard-mep.onrender.com/health`
- Type: HTTP(s), GET
- Interval: 5 minutes
- Expected response: `{"status":"ok"}`
- Expected status: Up
- Alert contact: the email address configured in UptimeRobot

The 5-minute monitor also helps keep the free Render service awake.

To inspect application logs:

1. Open the Render dashboard.
2. Select the QuizHub web service.
3. Open **Logs**.
4. Check for player entry, quiz submission, warning, and HTTP-related messages.

## Known limitations

- Render's free filesystem is ephemeral; player and attempt data resets.
- A free Render service can have a cold start.
- Flask's built-in server is used for the course project.
- Nicknames are not password-protected accounts.
