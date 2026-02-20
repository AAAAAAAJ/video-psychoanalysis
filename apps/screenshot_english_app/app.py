import base64
import csv
import io
import json
import os
import sqlite3
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, Response, flash, jsonify, redirect, render_template, request, url_for
from openai import OpenAI

load_dotenv()

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "english_app.db"

app = Flask(__name__)
app.secret_key = os.getenv("APP_SECRET_KEY", "dev-secret-change-me")


def now_iso() -> str:
    return datetime.utcnow().isoformat()


def ensure_column(conn: sqlite3.Connection, table: str, name: str, ddl: str) -> None:
    cols = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if name not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                source_filename TEXT NOT NULL,
                analysis_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS vocab_notebook (
                id TEXT PRIMARY KEY,
                word TEXT NOT NULL,
                lemma TEXT,
                pos TEXT,
                meaning_zh TEXT NOT NULL,
                source_sentence TEXT,
                example TEXT,
                created_at TEXT NOT NULL,
                review_status TEXT DEFAULT 'new',
                interval_days INTEGER DEFAULT 0,
                ease_factor REAL DEFAULT 2.5,
                repetitions INTEGER DEFAULT 0,
                next_review_at TEXT,
                last_review_at TEXT,
                UNIQUE(lemma, meaning_zh)
            )
            """
        )

        # Lightweight migration for old local DB.
        ensure_column(conn, "vocab_notebook", "review_status", "TEXT DEFAULT 'new'")
        ensure_column(conn, "vocab_notebook", "interval_days", "INTEGER DEFAULT 0")
        ensure_column(conn, "vocab_notebook", "ease_factor", "REAL DEFAULT 2.5")
        ensure_column(conn, "vocab_notebook", "repetitions", "INTEGER DEFAULT 0")
        ensure_column(conn, "vocab_notebook", "next_review_at", "TEXT")
        ensure_column(conn, "vocab_notebook", "last_review_at", "TEXT")

        conn.commit()
    finally:
        conn.close()


def db_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def extract_json(text: str) -> dict:
    payload = text.strip()
    if payload.startswith("```"):
        payload = payload.strip("`")
        payload = payload.replace("json\n", "", 1).strip()
    return json.loads(payload)


def analyze_image_bytes(image_bytes: bytes, mime_type: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY", "").strip() or os.getenv("DOUBAO_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY/DOUBAO_API_KEY is missing. Please configure it in .env.")

    model = (
        os.getenv("OPENAI_MODEL", "").strip()
        or os.getenv("DOUBAO_MODEL", "").strip()
        or "gpt-4.1-mini"
    )
    base_url = os.getenv("OPENAI_BASE_URL", "").strip() or os.getenv("DOUBAO_BASE_URL", "").strip()
    client_kwargs = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    client = OpenAI(**client_kwargs)

    prompt = (
        "You are an English learning assistant. "
        "Read the screenshot and return ONLY valid JSON with this exact top-level structure: "
        "{\"sentences\":[{\"text\":string,\"translation_zh\":string,\"grammar\":{\"summary\":string,\"key_points\":[string]}}],"
        "\"vocab_items\":[{\"word\":string,\"lemma\":string,\"pos\":string,\"meaning_zh\":string,\"source_sentence\":string,\"example\":string}]}. "
        "Rules: 1) keep original English sentence text exact as seen. "
        "2) grammar summary must be concise Chinese. "
        "3) vocab_items should focus on useful words/phrases, max 12 items. "
        "4) Do not include markdown or explanations outside JSON."
    )

    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{mime_type};base64,{image_b64}"

    try:
        response = client.responses.create(
            model=model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        {"type": "input_image", "image_url": data_url},
                    ],
                }
            ],
            temperature=0.2,
        )
        raw = response.output_text
    except Exception:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                }
            ],
            temperature=0.2,
        )
        raw = response.choices[0].message.content
        if isinstance(raw, list):
            raw = "\n".join(part.get("text", "") for part in raw if isinstance(part, dict))

    parsed = extract_json(raw)
    parsed.setdefault("sentences", [])
    parsed.setdefault("vocab_items", [])
    return parsed


def store_analysis(source_filename: str, analysis: dict) -> str:
    analysis_id = str(uuid.uuid4())
    conn = db_conn()
    try:
        conn.execute(
            "INSERT INTO analyses (id, source_filename, analysis_json, created_at) VALUES (?, ?, ?, ?)",
            (analysis_id, source_filename, json.dumps(analysis, ensure_ascii=False), now_iso()),
        )
        conn.commit()
    finally:
        conn.close()
    return analysis_id


def schedule_after_review(item: sqlite3.Row, rating: str) -> tuple[int, float, int, str, str]:
    ease = float(item["ease_factor"] or 2.5)
    reps = int(item["repetitions"] or 0)
    interval = int(item["interval_days"] or 0)

    if rating == "again":
        reps = 0
        interval = 1
        ease = max(1.3, ease - 0.2)
        status = "learning"
    else:
        if reps == 0:
            interval = 1 if rating == "hard" else 2
        elif reps == 1:
            interval = 3 if rating == "hard" else 6
        else:
            factor = 1.2 if rating == "hard" else (1.4 if rating == "good" else 1.8)
            interval = max(1, round(interval * factor * ease / 2.5))

        if rating == "hard":
            ease = max(1.3, ease - 0.15)
        elif rating == "good":
            ease = min(3.0, ease + 0.02)
        elif rating == "easy":
            ease = min(3.0, ease + 0.12)

        reps += 1
        status = "mastered" if reps >= 6 else "learning"

    next_review = (datetime.utcnow() + timedelta(days=interval)).isoformat()
    return interval, ease, reps, next_review, status


def save_vocab_item(payload: dict) -> bool:
    if not payload.get("word"):
        return False

    payload["lemma"] = (payload.get("lemma") or payload["word"]).strip().lower()
    payload["meaning_zh"] = (payload.get("meaning_zh") or "待补充释义").strip()
    payload["pos"] = (payload.get("pos") or "").strip()
    payload["source_sentence"] = (payload.get("source_sentence") or "").strip()
    payload["example"] = (payload.get("example") or "").strip()

    conn = db_conn()
    try:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO vocab_notebook
            (id, word, lemma, pos, meaning_zh, source_sentence, example, created_at, review_status, next_review_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid.uuid4()),
                payload["word"].strip(),
                payload["lemma"],
                payload["pos"],
                payload["meaning_zh"],
                payload["source_sentence"],
                payload["example"],
                now_iso(),
                "new",
                now_iso(),
            ),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


init_db()


@app.route("/")
def index():
    conn = db_conn()
    try:
        words = conn.execute(
            "SELECT word, meaning_zh, created_at FROM vocab_notebook ORDER BY created_at DESC LIMIT 12"
        ).fetchall()
        due_count = conn.execute(
            "SELECT COUNT(*) AS c FROM vocab_notebook WHERE next_review_at IS NULL OR next_review_at <= ?",
            (now_iso(),),
        ).fetchone()["c"]
    finally:
        conn.close()
    return render_template("index.html", words=words, due_count=due_count)


@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("image")
    if not file or not file.filename:
        flash("请先上传截图。", "error")
        return redirect(url_for("index"))

    image_bytes = file.read()
    if not image_bytes:
        flash("截图内容为空，请重新上传。", "error")
        return redirect(url_for("index"))

    try:
        analysis = analyze_image_bytes(image_bytes, file.mimetype or "image/png")
        analysis_id = store_analysis(file.filename, analysis)
    except Exception as exc:
        flash(f"分析失败: {exc}", "error")
        return redirect(url_for("index"))

    return render_template(
        "result.html", analysis=analysis, analysis_id=analysis_id, source_filename=file.filename
    )


@app.route("/analyze-batch", methods=["POST"])
def analyze_batch():
    files = [f for f in request.files.getlist("images") if f and f.filename]
    if not files:
        flash("请至少选择一张截图。", "error")
        return redirect(url_for("index"))

    results = []
    for file in files[:10]:
        image_bytes = file.read()
        if not image_bytes:
            continue
        try:
            analysis = analyze_image_bytes(image_bytes, file.mimetype or "image/png")
            analysis_id = store_analysis(file.filename, analysis)
            results.append(
                {
                    "analysis_id": analysis_id,
                    "source_filename": file.filename,
                    "analysis": analysis,
                    "error": "",
                }
            )
        except Exception as exc:
            results.append(
                {
                    "analysis_id": "",
                    "source_filename": file.filename,
                    "analysis": {"sentences": [], "vocab_items": []},
                    "error": str(exc),
                }
            )

    return render_template("batch_result.html", results=results)


@app.route("/analysis/<analysis_id>")
def view_analysis(analysis_id: str):
    conn = db_conn()
    try:
        row = conn.execute(
            "SELECT source_filename, analysis_json FROM analyses WHERE id = ?", (analysis_id,)
        ).fetchone()
    finally:
        conn.close()

    if not row:
        flash("分析记录不存在。", "error")
        return redirect(url_for("index"))

    return render_template(
        "result.html",
        analysis=json.loads(row["analysis_json"]),
        analysis_id=analysis_id,
        source_filename=row["source_filename"],
    )


@app.route("/vocab/add", methods=["POST"])
def add_vocab():
    payload = {
        "word": request.form.get("word", "").strip(),
        "lemma": request.form.get("lemma", "").strip(),
        "pos": request.form.get("pos", "").strip(),
        "meaning_zh": request.form.get("meaning_zh", "").strip(),
        "source_sentence": request.form.get("source_sentence", "").strip(),
        "example": request.form.get("example", "").strip(),
    }
    analysis_id = request.form.get("analysis_id", "").strip()

    if not payload["word"] or not payload["meaning_zh"]:
        flash("加入生词本失败：缺少单词或释义。", "error")
        return redirect(url_for("view_analysis", analysis_id=analysis_id))
    inserted = save_vocab_item(payload)
    if inserted:
        flash(f"已加入生词本: {payload['word']}", "success")
    else:
        flash(f"生词已存在: {payload['word']}", "success")
    return redirect(url_for("view_analysis", analysis_id=analysis_id))


@app.route("/vocab/quick-add", methods=["POST"])
def quick_add_vocab():
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"ok": False, "error": "word is required"}), 400

    payload = {
        "word": word,
        "lemma": str(data.get("lemma", "")).strip() or word.lower(),
        "pos": str(data.get("pos", "")).strip(),
        "meaning_zh": str(data.get("meaning_zh", "")).strip() or "待补充释义",
        "source_sentence": str(data.get("source_sentence", "")).strip(),
        "example": str(data.get("example", "")).strip(),
    }
    inserted = save_vocab_item(payload)
    return jsonify({"ok": True, "inserted": inserted, "word": payload["word"]})


@app.route("/vocab")
def vocab_list():
    conn = db_conn()
    try:
        rows = conn.execute(
            """
            SELECT id, word, lemma, pos, meaning_zh, source_sentence, example,
                   created_at, review_status, interval_days, repetitions, next_review_at
            FROM vocab_notebook
            ORDER BY created_at DESC
            """
        ).fetchall()
    finally:
        conn.close()
    return render_template("vocab.html", rows=rows)


@app.route("/review")
def review():
    conn = db_conn()
    try:
        rows = conn.execute(
            """
            SELECT id, word, lemma, pos, meaning_zh, source_sentence, example,
                   review_status, interval_days, repetitions, next_review_at
            FROM vocab_notebook
            WHERE next_review_at IS NULL OR next_review_at <= ?
            ORDER BY COALESCE(next_review_at, created_at) ASC
            LIMIT 30
            """,
            (now_iso(),),
        ).fetchall()
    finally:
        conn.close()
    return render_template("review.html", rows=rows)


@app.route("/review/<vocab_id>", methods=["POST"])
def submit_review(vocab_id: str):
    rating = request.form.get("rating", "").strip()
    if rating not in {"again", "hard", "good", "easy"}:
        flash("无效评分。", "error")
        return redirect(url_for("review"))

    conn = db_conn()
    try:
        row = conn.execute(
            "SELECT id, ease_factor, repetitions, interval_days FROM vocab_notebook WHERE id = ?",
            (vocab_id,),
        ).fetchone()
        if not row:
            flash("单词不存在。", "error")
            return redirect(url_for("review"))

        interval, ease, reps, next_review, status = schedule_after_review(row, rating)
        conn.execute(
            """
            UPDATE vocab_notebook
            SET interval_days = ?,
                ease_factor = ?,
                repetitions = ?,
                next_review_at = ?,
                last_review_at = ?,
                review_status = ?
            WHERE id = ?
            """,
            (interval, ease, reps, next_review, now_iso(), status, vocab_id),
        )
        conn.commit()
    finally:
        conn.close()

    return redirect(url_for("review"))


@app.route("/vocab/export.csv")
def export_vocab_csv():
    conn = db_conn()
    try:
        rows = conn.execute(
            """
            SELECT word, lemma, pos, meaning_zh, source_sentence, example,
                   review_status, interval_days, repetitions, next_review_at, created_at
            FROM vocab_notebook
            ORDER BY created_at DESC
            """
        ).fetchall()
    finally:
        conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "word",
            "lemma",
            "pos",
            "meaning_zh",
            "source_sentence",
            "example",
            "review_status",
            "interval_days",
            "repetitions",
            "next_review_at",
            "created_at",
        ]
    )
    for row in rows:
        writer.writerow([row[c] for c in row.keys()])

    csv_data = output.getvalue()
    return Response(
        csv_data,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=vocab_notebook.csv"},
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)
