from flask import Blueprint, render_template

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