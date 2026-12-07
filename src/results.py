from flask import Blueprint, render_template

from auth import current_player, login_required
from db import get_db


results_bp = Blueprint("results", __name__)


@results_bp.get("/leaderboard")
def leaderboard():
    rows = get_db().execute(
        """
        SELECT topic.title AS topic,
               player.nickname,
               MAX(attempt.score) AS best,
               MAX(attempt.total) AS total
        FROM attempt
        JOIN player ON player.id = attempt.player_id
        JOIN topic ON topic.id = attempt.topic_id
        GROUP BY topic.id, player.id
        ORDER BY topic.title, best DESC, player.nickname
        LIMIT 50
        """
    ).fetchall()
    return render_template("leaderboard.html", rows=rows)


@results_bp.get("/history")
@login_required
def history():
    rows = get_db().execute(
        """
        SELECT attempt.id,
               attempt.score,
               attempt.total,
               attempt.taken_at,
               topic.title AS topic
        FROM attempt
        JOIN topic ON topic.id = attempt.topic_id
        WHERE attempt.player_id = ?
        ORDER BY attempt.taken_at DESC, attempt.id DESC
        """,
        (current_player()["id"],),
    ).fetchall()
    return render_template("history.html", rows=rows)