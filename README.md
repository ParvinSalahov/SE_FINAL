# QuizHub

A quiz platform built with Flask and SQLite.

## Live site

https://quizzard-mep.onrender.com

The site runs on Render's free plan. After 15 minutes without traffic the service spins down, so the first request after an idle period can take about a minute while it wakes up. Players, attempts and scores are stored in a local SQLite file that is lost when the service restarts or redeploys; the quiz questions come back automatically from the JSON files in `src/data/`.

To check the live site from the repository root:

```bash
BASE_URL=https://quizzard-mep.onrender.com ./scripts/smoke_test.sh
```

## Run the tests

Run these commands from the repository root (the folder that contains `src/` and `tests/`).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest        # run all tests
pytest -v     # one line per test
```

`pytest.ini` points pytest at the `tests/` folder, so no path is needed.

The tests never touch a real database: every test uses a temporary SQLite file that is created and seeded automatically, so running them leaves no `quiz.db` behind.

## Docker configuration

| Variable | Default | Description |
|---|---|---|
| `PORT` | `5000` | Port the application listens on. Platforms such as Render may set this automatically. |
| `SECRET_KEY` | `dev-only-change-me` | Flask session signing key. Set a strong, private value in production. |
| `QUIZ_DB_PATH` | `src/quiz.db` locally; `/app/quiz.db` in Docker | SQLite database file path. Set this to a mounted volume path to persist attempts. |
| `GIT_SHA` | `unknown` | Image build revision; supported after the version-endpoint Docker change is merged. |

For example, set the session key when starting the container:

```bash
docker run --rm -e SECRET_KEY=replace-with-a-random-secret -p 5000:5000 quizhub:latest
```

## Delivery

- Merge a pull request into `main` to start the delivery workflow.
- GitHub Actions builds the Docker image and publishes it to GitHub Container Registry (GHCR).
- Each image is tagged `latest` and with the full commit SHA.
- Pull the latest published image with `docker pull ghcr.io/parvinsalahov/se_final:latest`.

Package page: https://github.com/ParvinSalahov/SE_FINAL/pkgs/container/se_final

Run the published image without building it yourself (the package is public, so no `docker login` is needed):

```bash
docker pull ghcr.io/parvinsalahov/se_final:latest
docker run --rm -p 5000:5000 ghcr.io/parvinsalahov/se_final:latest
```

## Docker troubleshooting

Build and run (from the repository root):

```bash
docker build -t quizhub:latest .
docker run --rm -p 5000:5000 quizhub:latest     # then open http://localhost:5000
```

| Symptom | Likely cause | Fix |
|---|---|---|
| `Bind for :::5000 failed: port is already allocated` | Port 5000 on your computer is already in use (another container or a local `python -m src.app`) | Stop the other one, or map another host port: `docker run --rm -p 5001:5000 quizhub:latest` and open `http://localhost:5001` |
| The page shows old code after you changed a file | The image was not rebuilt: a running container never sees new code | Stop the container, run `docker build -t quizhub:latest .` again, then `docker run` again |
| The container exits right after starting | An error while starting the app, usually an import error or a file missing from `src/` | `docker ps -a` to find the container id, then `docker logs <id>` and read the last lines |
| The site is reachable inside Docker but not from the browser | `-p` is missing: `EXPOSE 5000` only documents the port | Start with `-p 5000:5000` |
| Old players or scores show up in a fresh container | A local database was copied into the image | Ensure `.dockerignore` excludes `*.db` and `**/*.db`, then rebuild |

Useful commands:

```bash
docker ps                 # running containers, with their ids and ports
docker ps -a              # also stopped containers
docker logs <id>          # output of a container (use -f to follow it)
docker stop <id>          # stop a container
docker image ls           # images on your computer
```

### Data persistence demo

The database is created on first request and seeded with quiz content from `src/data/*.json`. Without a volume, player and attempt data is stored in the container's writable layer, so it is lost when that container is removed. With a named volume, the database survives container removal and recreation.

To try the volume-backed setup:

```bash
docker run --rm -p 5000:5000 -v quizdata:/data -e QUIZ_DB_PATH=/data/quiz.db quizhub:latest
```

Finish a quiz, stop the container with `Ctrl+C`, and run the same command again. **Observed:** the leaderboard/history attempt remained after restart with the named volume. Starting without `-v quizdata:/data` and completing a quiz showed the score on the leaderboard; after stopping and running without a volume again, the leaderboard showed “No scores yet.” Quiz topics and questions are reseeded from JSON in both cases.
