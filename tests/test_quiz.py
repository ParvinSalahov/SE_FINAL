from html import unescape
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
