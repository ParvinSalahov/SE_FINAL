from html import unescape
import logging
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from app import app
from db import get_db


def test_topics_page_displays_topic_names(player_client):
    with app.app_context():
        titles = [
            row["title"]
            for row in get_db().execute("SELECT title FROM topic").fetchall()
        ]

    response = player_client.get("/topics")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    for title in titles:
        assert title in html


def test_unknown_quiz_topic_returns_404(player_client):
    response = player_client.get("/quiz/not-a-real-topic")

    assert response.status_code == 404


def test_quiz_page_displays_questions_without_correctness_data(player_client):
    with app.app_context():
        conn = get_db()
        topic = conn.execute("SELECT id, slug FROM topic LIMIT 1").fetchone()
        questions = conn.execute(
            "SELECT text FROM question WHERE topic_id = ?",
            (topic["id"],),
        ).fetchall()

    response = player_client.get(f"/quiz/{topic['slug']}")
    page = unescape(response.get_data(as_text=True))

    assert response.status_code == 200
    assert questions
    for question in questions:
        assert question["text"] in page
    assert "is_correct" not in page


def _quiz_questions():
    with app.app_context():
        conn = get_db()
        topic = conn.execute("SELECT id, slug FROM topic LIMIT 1").fetchone()
        questions = conn.execute(
            "SELECT id FROM question WHERE topic_id = ? ORDER BY id",
            (topic["id"],),
        ).fetchall()
        choices = conn.execute(
            """
            SELECT question.id AS question_id, choice.id AS choice_id
            FROM question
            JOIN choice ON choice.question_id = question.id
            WHERE question.topic_id = ? AND choice.is_correct = 1
            ORDER BY question.id
            """,
            (topic["id"],),
        ).fetchall()

    return topic["slug"], questions, choices


def test_submitting_correct_choices_shows_full_score(player_client):
    slug, questions, choices = _quiz_questions()
    response = player_client.post(
        f"/quiz/{slug}",
        data={
            f"q_{choice['question_id']}": str(choice["choice_id"])
            for choice in choices
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert f"You scored {len(questions)} / {len(questions)}".encode() in response.data
    with app.app_context():
        attempt = get_db().execute(
            "SELECT score, total FROM attempt ORDER BY id DESC LIMIT 1"
        ).fetchone()
    assert (attempt["score"], attempt["total"]) == (len(questions), len(questions))


def test_submitting_no_answers_scores_zero(player_client):
    slug, questions, _ = _quiz_questions()
    response = player_client.post(
        f"/quiz/{slug}",
        data={},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert f"You scored 0 / {len(questions)}".encode() in response.data
    with app.app_context():
        attempt = get_db().execute(
            "SELECT score, total FROM attempt ORDER BY id DESC LIMIT 1"
        ).fetchone()
    assert (attempt["score"], attempt["total"]) == (0, len(questions))


def test_another_player_cannot_view_result(player_client):
    slug, _, choices = _quiz_questions()
    response = player_client.post(
        f"/quiz/{slug}",
        data={
            f"q_{choice['question_id']}": str(choice["choice_id"])
            for choice in choices
        },
    )
    attempt_id = response.headers["Location"].rsplit("/", 1)[-1]
    client = player_client.application.test_client()
    client.post("/enter", data={"nickname": "different_player"})

    response = client.get(f"/result/{attempt_id}")

    assert response.status_code == 404


def test_quiz_submission_is_logged(player_client, caplog):
    caplog.set_level(logging.INFO, logger=app.logger.name)
    slug, questions, choices = _quiz_questions()

    response = player_client.post(
        f"/quiz/{slug}",
        data={
            f"q_{choice['question_id']}": str(choice["choice_id"])
            for choice in choices
        },
    )

    assert response.status_code == 302
    assert any(
        "quiz_submitted nickname=tester topic=" in record.message
        and f"score={len(questions)}/{len(questions)}" in record.message
        for record in caplog.records
    )
