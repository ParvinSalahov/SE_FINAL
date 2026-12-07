import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from app import app
from db import get_db


def _create_player(nickname):
    return get_db().execute(
        "INSERT INTO player (nickname) VALUES (?)",
        (nickname,),
    ).lastrowid


def _create_attempt(player_id, topic_id, score, taken_at):
    return get_db().execute(
        """
        INSERT INTO attempt (player_id, topic_id, score, total, taken_at)
        VALUES (?, ?, ?, 10, ?)
        """,
        (player_id, topic_id, score, taken_at),
    )


def test_leaderboard_shows_empty_state(client):
    response = client.get("/leaderboard")

    assert response.status_code == 200
    assert b"No scores yet" in response.data


def test_leaderboard_orders_players_by_best_score(client):
    with app.app_context():
        conn = get_db()
        topic_id = conn.execute("SELECT id FROM topic LIMIT 1").fetchone()["id"]
        low_player_id = _create_player("low_scorer")
        high_player_id = _create_player("high_scorer")
        _create_attempt(low_player_id, topic_id, 3, "2026-01-01 10:00:00")
        _create_attempt(high_player_id, topic_id, 9, "2026-01-01 10:00:00")
        conn.commit()

    response = client.get("/leaderboard")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert html.index("high_scorer") < html.index("low_scorer")


def test_history_redirects_without_nickname(client):
    response = client.get("/history")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_history_shows_only_current_player_attempts(player_client):
    with app.app_context():
        conn = get_db()
        topic_id = conn.execute("SELECT id FROM topic LIMIT 1").fetchone()["id"]
        current_player_id = conn.execute(
            "SELECT id FROM player WHERE nickname = ?",
            ("tester",),
        ).fetchone()["id"]
        other_player_id = _create_player("another_player")
        _create_attempt(
            current_player_id,
            topic_id,
            4,
            "2026-01-01 10:00:00",
        )
        _create_attempt(
            current_player_id,
            topic_id,
            8,
            "2026-01-02 10:00:00",
        )
        _create_attempt(
            other_player_id,
            topic_id,
            10,
            "2026-01-03 10:00:00",
        )
        conn.commit()

    response = player_client.get("/history")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "8 / 10" in html
    assert "4 / 10" in html
    assert "10 / 10" not in html
    assert html.index("8 / 10") < html.index("4 / 10")
