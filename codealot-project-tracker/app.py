import os
import sqlite3
import subprocess
from datetime import datetime, timezone

from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "projects.db")
REPO_DIR = os.path.dirname(os.path.abspath(__file__))
GITHUB_REPO = "CodealotBot/project-tracker"
CURRENT_VERSION = "1.0.0"


def get_current_commit():
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=REPO_DIR,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()[:7]
    except Exception:
        pass
    return "unknown"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
        """
    )
    conn.commit()
    conn.close()


# Initialize on import (gunicorn/uwsgi compatible) and on direct run
init_db()


@app.route("/")
def index():
    conn = get_db()
    projects = conn.execute(
        """
        SELECT p.*,
               COUNT(i.id) AS total,
               SUM(CASE WHEN i.completed = 1 THEN 1 ELSE 0 END) AS done
        FROM projects p
        LEFT JOIN items i ON i.project_id = p.id
        GROUP BY p.id
        ORDER BY p.created_at DESC
        """
    ).fetchall()
    conn.close()
    # Attach computed progress to each project row
    enriched = []
    for p in projects:
        total = p["total"] or 0
        done = p["done"] or 0
        progress = int((done / total) * 100) if total else 0
        enriched.append({**p, "total": total, "done": done, "progress": progress})
    return render_template(
        "index.html",
        projects=enriched,
        current_version=CURRENT_VERSION,
        local_commit=get_current_commit(),
    )


@app.route("/project", methods=["POST"])
def create_project():
    name = (request.form.get("name") or "").strip()
    if not name:
        return redirect(url_for("index"))
    conn = get_db()
    conn.execute(
        "INSERT INTO projects (name, created_at) VALUES (?, ?)",
        (name, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    project_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    return redirect(url_for("project_detail", project_id=project_id))


@app.route("/project/<int:project_id>")
def project_detail(project_id):
    conn = get_db()
    project = conn.execute(
        "SELECT * FROM projects WHERE id = ?", (project_id,)
    ).fetchone()
    if not project:
        conn.close()
        return "Project not found", 404
    items = conn.execute(
        "SELECT * FROM items WHERE project_id = ? ORDER BY created_at", (project_id,)
    ).fetchall()
    total = len(items)
    done = sum(1 for i in items if i["completed"])
    progress = int((done / total) * 100) if total else 0
    conn.close()
    return render_template(
        "project.html",
        project=project,
        items=items,
        progress=progress,
        total=total,
        done=done,
    )


@app.route("/project/<int:project_id>/items", methods=["POST"])
def add_item(project_id):
    text = (request.form.get("text") or "").strip()
    if not text:
        return redirect(url_for("project_detail", project_id=project_id))
    conn = get_db()
    conn.execute(
        "INSERT INTO items (project_id, text, completed, created_at) VALUES (?, ?, 0, ?)",
        (project_id, text, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("project_detail", project_id=project_id))


@app.route("/item/<int:item_id>/toggle", methods=["POST"])
def toggle_item(item_id):
    conn = get_db()
    row = conn.execute(
        "SELECT project_id, completed FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    if row:
        conn.execute(
            "UPDATE items SET completed = ? WHERE id = ?",
            (0 if row["completed"] else 1, item_id),
        )
        conn.commit()
        project_id = row["project_id"]
    else:
        project_id = None
    conn.close()
    if project_id is None:
        return "Item not found", 404
    return redirect(url_for("project_detail", project_id=project_id))


@app.route("/item/<int:item_id>/edit", methods=["POST"])
def edit_item(item_id):
    text = (request.form.get("text") or "").strip()
    project_id = request.form.get("project_id")
    if text and project_id:
        conn = get_db()
        conn.execute("UPDATE items SET text = ? WHERE id = ?", (text, item_id))
        conn.commit()
        conn.close()
    return redirect(url_for("project_detail", project_id=int(project_id)) if project_id else url_for("index"))


@app.route("/item/<int:item_id>/delete", methods=["POST"])
def delete_item(item_id):
    conn = get_db()
    row = conn.execute(
        "SELECT project_id FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    project_id = row["project_id"] if row else None
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    if project_id is None:
        return "Item not found", 404
    return redirect(url_for("project_detail", project_id=project_id))


@app.route("/project/<int:project_id>/delete", methods=["POST"])
def delete_project(project_id):
    conn = get_db()
    conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


# --- Update checker ---------------------------------------------------------

@app.route("/update/check", methods=["GET"])
def check_update():
    """Compare the local commit against the latest commit on GitHub main."""
    local = get_current_commit()
    remote = None
    ahead = False
    try:
        import urllib.request, json
        url = f"https://api.github.com/repos/{GITHUB_REPO}/commits/main"
        req = urllib.request.Request(url, headers={"User-Agent": "project-tracker"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())
            remote = data.get("sha", "")[:7]
    except Exception:
        remote = None

    if remote and local != "unknown" and remote != local:
        ahead = True

    return jsonify({
        "current_version": CURRENT_VERSION,
        "local_commit": local,
        "remote_commit": remote,
        "update_available": ahead,
    })


@app.route("/update/pull", methods=["POST"])
def pull_update():
    """Pull the latest changes from the origin remote and report the new commit."""
    try:
        result = subprocess.run(
            ["git", "pull", "--ff-only", "origin", "main"],
            cwd=REPO_DIR,
            capture_output=True,
            text=True,
            timeout=30,
        )
        new_commit = get_current_commit()
        return jsonify({
            "ok": result.returncode == 0,
            "output": result.stdout + result.stderr,
            "new_commit": new_commit,
        })
    except Exception as exc:
        return jsonify({"ok": False, "output": str(exc), "new_commit": get_current_commit()}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
