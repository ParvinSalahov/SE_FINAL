import logging
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from flask import Flask, jsonify, render_template, request
from markupsafe import escape
from flask import jsonify
import db
from auth import auth_bp, current_player
from quiz import quiz_bp
from results import results_bp


app = Flask(__name__)
app.logger.setLevel(logging.INFO)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "dev-only-change-me",
)
app.config["DATABASE"] = os.environ.get(
    "QUIZ_DB_PATH",
    os.path.join(BASE_DIR, "quiz.db"),
)

db.init_app(app)

app.register_blueprint(auth_bp)
app.register_blueprint(quiz_bp)
app.register_blueprint(results_bp)

@app.before_request
def rollback_drill():
    if os.environ.get("QUIZHUB_ROLLBACK_DRILL") == "1":
        if request.path not in ("/health", "/version"):
            app.logger.error(
                "Rollback drill: QuizHub service unavailable"
            )
            return "Service temporarily unavailable", 503

def get_build_version():
    revision = (
        os.environ.get("RENDER_GIT_COMMIT")
        or os.environ.get("GIT_SHA")
        or "unknown"
    )
    return revision[:7]


@app.get("/version")
def version():
    return jsonify(app="QuizHub", version=get_build_version())


@app.context_processor
def inject_build_version():
    return {"build_version": get_build_version()}

@app.get("/")
def home():
    conn = db.get_db()
    stats = {
        "topics": conn.execute("SELECT COUNT(*) FROM topic").fetchone()[0],
        "questions": conn.execute("SELECT COUNT(*) FROM question").fetchone()[0],
        "attempts": conn.execute("SELECT COUNT(*) FROM attempt").fetchone()[0],
    }
    return render_template(
        "index.html",
        player=current_player(),
        stats=stats,
    )


@app.get("/greet/<name>")
def greet(name):
    return f"Hello, {escape(name)}!"

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.errorhandler(404)
def page_not_found(error):
    app.logger.warning("not_found")
    return render_template("404.html"), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)