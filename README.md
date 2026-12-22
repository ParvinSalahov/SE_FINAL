# QuizHub

QuizHub is an educational web application built with Flask and SQLite that allows users to take quizzes across five academic subjects, receive instant feedback, review answer explanations, track their performance, and compete through a leaderboard. Developed as the Software Engineering final project, QuizHub demonstrates a complete software engineering lifecycle, including collaborative development with Git and GitHub, automated testing, continuous integration, Docker containerization, continuous delivery to GHCR, automated deployment on Render, and application monitoring with rollback.

![Python CI](https://github.com/ParvinSalahov/SE_FINAL/actions/workflows/ci.yml/badge.svg)

## Team

| Member | GitHub user | Responsibility |
|---|---|---|
| Parvin Salahov | ParvinSalahov | Backend, database, authentication, Docker, health/version |
|Mahammad Javadzade| MahammadMaga | Quiz engine, routes, leaderboard/history, CD, logging |
| Eldar Mutallimov | mutallimov7 | Templates/CSS, tests, CI, Render, rollback |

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

### Run tests with Docker

Build the application image:

```powershell
docker build -t quizhub:latest .
```

Run the test suite inside a Docker container:

```powershell
docker run --rm -v "${PWD}:/project" -w /project quizhub:latest python -m pytest -v
```

The test suite uses temporary SQLite databases to avoid modifying application data.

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

- Developers create feature branches and open pull requests.
- GitHub Actions CI installs dependencies and runs pytest.
- Pull requests are reviewed before merging into `main`.
- A merge to `main` triggers the CD workflow.
- CD builds and publishes the Docker image to GHCR.
- Each image receives a `latest` tag and a commit-SHA tag.
- Render independently detects changes to `main` and
  automatically builds and deploys the application.
- UptimeRobot monitors application availability.

### Pipeline overview

```text
Developer commit
       |
Feature branch
       |
Pull request
       |
CI (pytest) + Code review
       |
Merge to main
       |
       +--> CD --> Docker image --> GHCR
       |
       +--> Render Auto-Deploy
                    |
                Live site
                    |
               UptimeRobot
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


## Design Patterns

### Decorator Pattern

The project uses the Decorator Pattern through the `login_required` decorator implemented in `src/auth.py`.

This decorator adds authentication checks to protected routes without modifying their original business logic.

**Benefits:**
- Reduces duplicated authentication code.
- Separates authentication from business logic.
- Improves maintainability and reusability.
- Provides consistent access control across protected routes.

### Modular Architecture

The application uses Flask Blueprints to separate authentication, quiz functionality, and results management into independent modules.

This architectural approach improves separation of concerns, maintainability, and collaboration between team members.


## Known limitations

- Render's free filesystem is ephemeral; player and attempt data resets.
- A free Render service can have a cold start.
- Flask's built-in server is used for the course project.
- Nicknames are not password-protected accounts.
