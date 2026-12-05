# QuizHub

A quiz platform built with Flask and SQLite.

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
