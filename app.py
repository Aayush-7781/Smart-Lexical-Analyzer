"""
app.py
Main Flask Web Application for Smart Lexical Analyzer and Token Management System.
Provides web dashboard routes, REST API endpoints for lexical analysis,
sample code loading, and PostgreSQL history management.
"""

import os
import logging
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import psycopg2
from config import Config
from lexer import SmartLexicalAnalyzer
from database import DatabaseManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

lexer_engine = SmartLexicalAnalyzer()
db_manager = DatabaseManager()

# Attempt automatic PostgreSQL table initialization on startup
db_ok, db_status_msg = db_manager.initialize_database()
if db_ok:
    logger.info(db_status_msg)
else:
    logger.warning("Startup DB Notice: %s", db_status_msg)


def load_sample_files() -> dict:
    """Read sample C programs from the sample_programs/ directory."""
    samples_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_programs")
    samples = {}
    if os.path.isdir(samples_dir):
        for fname in sorted(os.listdir(samples_dir)):
            if fname.endswith(".c"):
                fpath = os.path.join(samples_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    samples[fname] = f.read()
    return samples


@app.route("/", methods=["GET"])
def index():
    """Render the main Smart Lexical Analyzer dashboard."""
    db_connected, db_message = db_manager.test_connection()
    recent_history = []
    if db_connected:
        try:
            recent_history = db_manager.get_all_history(limit=8)
        except psycopg2.Error as exc:
            logger.error("Error fetching recent history: %s", exc)
            db_connected = False
            db_message = f"Database query error: {exc}"

    samples = load_sample_files()
    return render_template(
        "index.html",
        db_connected=db_connected,
        db_message=db_message,
        recent_history=recent_history,
        samples=samples,
    )


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """
    Execute lexical analysis on submitted source code, save all results to PostgreSQL,
    and return JSON payload with tokens, symbol table, lexical errors, and statistics.
    """
    payload = request.get_json(silent=True) or {}
    source_code = payload.get("source_code", "")

    if not source_code or not source_code.strip():
        return jsonify({"success": False, "error": "Please enter C-like source code before running analysis."}), 400

    # Perform lexical analysis
    result = lexer_engine.analyze(source_code)

    # Persist results to PostgreSQL
    try:
        db_manager.initialize_database()
        analysis_id = db_manager.save_analysis(source_code, result)
        return jsonify(
            {
                "success": True,
                "analysis_id": analysis_id,
                "db_saved": True,
                "message": f"Lexical analysis completed and saved to PostgreSQL (Analysis ID #{analysis_id}).",
                "data": result,
            }
        )
    except psycopg2.Error as exc:
        logger.error("PostgreSQL save error during /api/analyze: %s", exc)
        return jsonify(
            {
                "success": True,
                "analysis_id": None,
                "db_saved": False,
                "warning": f"Lexical analysis completed, but PostgreSQL save failed: {exc}",
                "data": result,
            }
        )


@app.route("/api/samples/<sample_name>", methods=["GET"])
def api_get_sample(sample_name: str):
    """Return content of a requested sample program."""
    samples = load_sample_files()
    if sample_name not in samples:
        return jsonify({"success": False, "error": "Requested sample file not found."}), 404
    return jsonify({"success": True, "filename": sample_name, "source_code": samples[sample_name]})


@app.route("/history", methods=["GET"])
def history():
    """Render full PostgreSQL analysis history view."""
    db_connected, db_message = db_manager.test_connection()
    records = []
    if db_connected:
        try:
            records = db_manager.get_all_history(limit=100)
        except psycopg2.Error as exc:
            flash(f"Failed to load history from PostgreSQL: {exc}", "danger")
    else:
        flash(db_message, "danger")

    return render_template(
        "history.html",
        records=records,
        db_connected=db_connected,
        db_message=db_message,
    )


@app.route("/result/<int:analysis_id>", methods=["GET"])
def view_result(analysis_id: int):
    """Retrieve and render detailed results for a previously stored PostgreSQL analysis."""
    try:
        record = db_manager.get_analysis_by_id(analysis_id)
        if not record:
            flash(f"Analysis record #{analysis_id} was not found in PostgreSQL.", "warning")
            return redirect(url_for("history"))
        return render_template("result.html", record=record)
    except psycopg2.Error as exc:
        flash(f"Database error while retrieving analysis #{analysis_id}: {exc}", "danger")
        return redirect(url_for("history"))


@app.route("/delete/<int:analysis_id>", methods=["POST"])
def delete_result(analysis_id: int):
    """Delete an analysis record from PostgreSQL."""
    try:
        deleted = db_manager.delete_analysis(analysis_id)
        if deleted:
            flash(f"Analysis #{analysis_id} and its linked tokens/symbols/errors were deleted.", "success")
        else:
            flash(f"Analysis #{analysis_id} not found.", "warning")
    except psycopg2.Error as exc:
        flash(f"Error deleting analysis #{analysis_id}: {exc}", "danger")
    return redirect(url_for("history"))


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint verifying Flask and PostgreSQL status."""
    db_connected, db_message = db_manager.test_connection()
    return jsonify(
        {
            "status": "ok",
            "database_connected": db_connected,
            "database_message": db_message,
            "database_name": Config.DB_NAME,
        }
    )


if __name__ == "__main__":
    app.run(host=Config.APP_HOST, port=Config.APP_PORT, debug=Config.DEBUG)
