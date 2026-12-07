from flask import template_rendered

from app import app
from db import get_db


def get_home_stats(client):
    contexts = []

    def capture(sender, template, context, **extra):
        if template.name == "index.html":
            contexts.append(context.copy())

    template_rendered.connect(capture, app)
    try:
        response = client.get("/")
    finally:
        template_rendered.disconnect(capture, app)

    assert response.status_code == 200
    assert contexts
    return contexts[-1]["stats"]


def test_home_statistics_update_with_database(client):
    stats = get_home_stats(client)
    assert stats["topics"] >= 1
    assert stats["questions"] >= 10
    assert stats["attempts"] == 0

    with app.app_context():
        conn = get_db()
        player_id = conn.execute(
            "INSERT INTO player (nickname) VALUES (?)",
            ("stats_test",),
        ).lastrowid
        topic_id = conn.execute(
            "SELECT id FROM topic LIMIT 1"
        ).fetchone()["id"]

        conn.execute(
            """
            INSERT INTO attempt (player_id, topic_id, score, total)
            VALUES (?, ?, 0, 0)
            """,
            (player_id, topic_id),
        )
        conn.commit()

    assert get_home_stats(client)["attempts"] == 1