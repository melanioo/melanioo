from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "prooflayer.db"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
    init_db()

    @app.route("/")
    def index():
        conn = get_conn()
        tasks = conn.execute(
            """
            SELECT t.*, p.id AS proof_id, p.proof_hash, p.created_at AS proof_created_at
            FROM tasks t
            LEFT JOIN proofs p ON p.task_id = t.id
            ORDER BY t.created_at DESC
            """
        ).fetchall()
        stats = {
            "total_tasks": conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0],
            "proved_tasks": conn.execute("SELECT COUNT(*) FROM proofs").fetchone()[0],
        }
        conn.close()
        return render_template("index.html", tasks=tasks, stats=stats)

    @app.post("/tasks")
    def create_task():
        title = request.form.get("title", "").strip()
        assignee = request.form.get("assignee", "").strip()
        location = request.form.get("location", "").strip()
        notes = request.form.get("notes", "").strip()

        if not title or not assignee:
            flash("Task title and assignee are required.", "error")
            return redirect(url_for("index"))

        conn = get_conn()
        conn.execute(
            "INSERT INTO tasks (id, title, assignee, location, notes, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                str(uuid4()),
                title,
                assignee,
                location,
                notes,
                utc_now_iso(),
            ),
        )
        conn.commit()
        conn.close()

        flash("Task created successfully.", "success")
        return redirect(url_for("index"))

    @app.get("/tasks/<task_id>/prove")
    def prove_task_form(task_id: str):
        conn = get_conn()
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        existing = conn.execute("SELECT * FROM proofs WHERE task_id = ?", (task_id,)).fetchone()
        conn.close()

        if task is None:
            flash("Task not found.", "error")
            return redirect(url_for("index"))

        return render_template("prove_task.html", task=task, existing=existing)

    @app.post("/tasks/<task_id>/prove")
    def prove_task(task_id: str):
        conn = get_conn()
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if task is None:
            conn.close()
            flash("Task not found.", "error")
            return redirect(url_for("index"))

        if conn.execute("SELECT id FROM proofs WHERE task_id = ?", (task_id,)).fetchone():
            conn.close()
            flash("A proof certificate already exists for this task.", "error")
            return redirect(url_for("prove_task_form", task_id=task_id))

        lat = request.form.get("lat", "").strip()
        lng = request.form.get("lng", "").strip()
        accuracy = request.form.get("accuracy", "").strip()
        verifier_note = request.form.get("verifier_note", "").strip()
        evidence = request.files.get("evidence")

        if not lat or not lng or evidence is None or evidence.filename == "":
            conn.close()
            flash("Location + live evidence capture are required.", "error")
            return redirect(url_for("prove_task_form", task_id=task_id))

        filename = f"{uuid4()}_{secure_filename(evidence.filename)}"
        file_path = UPLOAD_DIR / filename
        evidence.save(file_path)

        proof_payload = {
            "task_id": task_id,
            "captured_at": utc_now_iso(),
            "lat": lat,
            "lng": lng,
            "accuracy": accuracy,
            "verifier_note": verifier_note,
            "assignee": task["assignee"],
            "title": task["title"],
            "filename": filename,
        }
        proof_hash = hashlib.sha256(json.dumps(proof_payload, sort_keys=True).encode("utf-8")).hexdigest()

        conn.execute(
            """
            INSERT INTO proofs (
                id, task_id, evidence_filename, lat, lng, accuracy,
                verifier_note, proof_hash, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid4()),
                task_id,
                filename,
                lat,
                lng,
                accuracy,
                verifier_note,
                proof_hash,
                proof_payload["captured_at"],
            ),
        )
        conn.commit()
        conn.close()

        flash("Proof certificate generated.", "success")
        return redirect(url_for("view_certificate", task_id=task_id))

    @app.get("/tasks/<task_id>/certificate")
    def view_certificate(task_id: str):
        conn = get_conn()
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        proof = conn.execute("SELECT * FROM proofs WHERE task_id = ?", (task_id,)).fetchone()
        conn.close()

        if task is None or proof is None:
            flash("Certificate not found.", "error")
            return redirect(url_for("index"))

        return render_template("certificate.html", task=task, proof=proof)

    @app.get("/uploads/<path:filename>")
    def uploads(filename: str):
        return send_from_directory(UPLOAD_DIR, filename)

    return app


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            assignee TEXT NOT NULL,
            location TEXT,
            notes TEXT,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS proofs (
            id TEXT PRIMARY KEY,
            task_id TEXT NOT NULL UNIQUE,
            evidence_filename TEXT NOT NULL,
            lat TEXT NOT NULL,
            lng TEXT NOT NULL,
            accuracy TEXT,
            verifier_note TEXT,
            proof_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (task_id) REFERENCES tasks(id)
        );
        """
    )
    conn.commit()
    conn.close()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
