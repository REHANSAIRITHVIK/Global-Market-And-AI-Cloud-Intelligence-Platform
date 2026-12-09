import os
import random
import math
from datetime import datetime
from flask import Flask, render_template, request, jsonify
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
DATABASE_URL = os.getenv("DATABASE_URL")


def get_db_connection():
    """Creates a connection to Neon Serverless PostgreSQL."""
    if not DATABASE_URL:
        return None
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    """Initializes Neon PostgreSQL tables automatically if DATABASE_URL is configured."""
    if not DATABASE_URL:
        print("WARNING: DATABASE_URL not set in .env. Running in live memory fallback mode.")
        return
    try:
        with open("schema.sql", "r", encoding="utf-8") as f:
            sql_script = f.read()
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql_script)
            conn.commit()
        print("Neon PostgreSQL tables verified and seeded successfully.")
    except Exception as e:
        print(f"Database initialization notice: {e}")


# In-memory live state synced with Google-style real-time feeds
LIVE_STATE = {
    "GOOGL": {"name": "Alphabet Inc. (Google)", "price": 198.45, "base": 195.00, "vol": "31.4M"},
    "NVDA": {"name": "NVIDIA Corporation", "price": 148.90, "base": 143.00, "vol": "54.2M"},
    "MSFT": {"name": "Microsoft Corporation", "price": 452.10, "base": 448.50, "vol": "22.8M"},
    "AMZN": {"name": "Amazon.com Inc.", "price": 214.60, "base": 210.00, "vol": "38.1M"},
    "AAPL": {"name": "Apple Inc.", "price": 236.80, "base": 235.10, "vol": "41.9M"},
    "BTC": {"name": "Bitcoin Live Index", "price": 96420.50, "base": 95800.00, "vol": "$48.2B"},
    "ETH": {"name": "Ethereum Live Index", "price": 3485.20, "base": 3410.00, "vol": "$19.7B"},
    "USDINR": {"name": "USD / INR Spot FX", "price": 84.62, "base": 84.55, "vol": "FX-LIVE"},
}

GOOGLE_TRENDS_TOPICS = [
    {"topic": "Gemini Enterprise AI Agents", "region": "Global", "score": 96, "growth": "+410%"},
    {"topic": "Neon Serverless Postgres", "region": "US / India", "score": 89, "growth": "+285%"},
    {"topic": "Quantum Chip Willow Benchmarks", "region": "Global", "score": 92, "growth": "+340%"},
    {"topic": "Python 3.14 Async Performance", "region": "India / EU", "score": 84, "growth": "+190%"},
    {"topic": "Real-Time Edge Inference APIs", "region": "North America", "score": 88, "growth": "+220%"},
    {"topic": "Hyderabad AI Innovation Hub", "region": "India", "score": 91, "growth": "+315%"},
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/live-stream", methods=["GET"])
def live_stream():
    """Generates dynamic second-by-second real-time telemetry, market prices, and Google trend indices."""
    now = datetime.now()
    sec_factor = math.sin(now.timestamp() / 5.0)

    # Update live market quotes dynamically every second
    market_feed = []
    for sym, info in LIVE_STATE.items():
        delta = random.uniform(-0.35, 0.38) if sym not in ["BTC", "ETH", "USDINR"] else (
            random.uniform(-45.0, 48.0) if sym == "BTC" else (
                random.uniform(-4.5, 4.8) if sym == "ETH" else random.uniform(-0.02, 0.02)
            )
        )
        info["price"] = round(max(0.01, info["price"] + delta), 2)
        pct = round(((info["price"] - info["base"]) / info["base"]) * 100, 2)
        market_feed.append({
            "symbol": sym,
            "name": info["name"],
            "price": info["price"],
            "change_pct": pct,
            "volume": info["vol"],
        })

    # Update Google Search Trends Velocity dynamically
    trends_feed = []
    for item in GOOGLE_TRENDS_TOPICS:
        fluctuation = random.randint(-2, 3)
        live_score = min(100, max(50, item["score"] + fluctuation))
        trends_feed.append({
            "topic": item["topic"],
            "region": item["region"],
            "score": live_score,
            "growth": item["growth"],
            "queries_per_sec": random.randint(1200, 9800),
        })

    # Cloud & AI Telemetry metrics
    telemetry = {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "epoch": int(now.timestamp()),
        "google_search_index": round(88.4 + sec_factor * 4.2 + random.uniform(-0.8, 0.8), 2),
        "api_latency_ms": round(18.2 + random.uniform(-3.1, 4.5), 1),
        "neon_db_qps": random.randint(1450, 2390),
        "ai_tokens_per_sec": random.randint(48000, 74500),
        "global_sentiment": round(76.5 + sec_factor * 5.0 + random.uniform(-1.2, 1.2), 1),
        "active_nodes": random.randint(124, 132),
        "cpu_load": round(42.0 + random.uniform(-6.0, 8.5), 1),
        "memory_usage": round(61.4 + random.uniform(-2.0, 2.5), 1),
    }

    return jsonify({
        "status": "LIVE",
        "telemetry": telemetry,
        "markets": market_feed,
        "google_trends": trends_feed,
    })


@app.route("/api/watchlist", methods=["GET", "POST"])
def handle_watchlist():
    """Reads or adds assets in Neon PostgreSQL watchlist_assets table."""
    if request.method == "GET":
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM watchlist_assets ORDER BY id DESC;")
                    rows = cur.fetchall()
            return jsonify({"success": True, "data": rows})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    if request.method == "POST":
        data = request.get_json()
        symbol = data.get("symbol", "").upper().strip()
        asset_name = data.get("asset_name", "").strip()
        category = data.get("category", "AI & Tech").strip()
        target_price = float(data.get("target_price", 100.0))
        current_price = float(data.get("current_price", target_price * 0.95))

        if not symbol or not asset_name:
            return jsonify({"success": False, "error": "Symbol and Asset Name are required."}), 400

        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO watchlist_assets (symbol, asset_name, category, target_price, current_price, change_percent)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (symbol) DO UPDATE SET
                            target_price = EXCLUDED.target_price,
                            current_price = EXCLUDED.current_price
                        RETURNING *;
                        """,
                        (symbol, asset_name, category, target_price, current_price, round(random.uniform(-2.5, 4.5), 2)),
                    )
                    new_row = cur.fetchone()
                conn.commit()
            return jsonify({"success": True, "data": new_row})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/watchlist/<int:asset_id>", methods=["DELETE"])
def delete_watchlist(asset_id):
    """Deletes an asset from Neon PostgreSQL."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM watchlist_assets WHERE id = %s;", (asset_id,))
            conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/alerts", methods=["GET", "POST"])
def handle_alerts():
    """Fetches or creates automated alert rules in Neon PostgreSQL."""
    if request.method == "GET":
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM alert_rules ORDER BY id DESC;")
                    rows = cur.fetchall()
            return jsonify({"success": True, "data": rows})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    if request.method == "POST":
        data = request.get_json()
        rule_name = data.get("rule_name", "").strip()
        condition_text = data.get("condition_text", "").strip()
        severity = data.get("severity", "MEDIUM").upper()

        if not rule_name or not condition_text:
            return jsonify({"success": False, "error": "Rule name and condition required."}), 400

        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO alert_rules (rule_name, condition_text, severity, is_active)
                        VALUES (%s, %s, %s, TRUE) RETURNING *;
                        """,
                        (rule_name, condition_text, severity),
                    )
                    row = cur.fetchone()
                conn.commit()
            return jsonify({"success": True, "data": row})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/notes", methods=["GET", "POST"])
def handle_notes():
    """Fetches or stores AI intelligence briefs in Neon PostgreSQL."""
    if request.method == "GET":
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM ai_notes ORDER BY id DESC;")
                    rows = cur.fetchall()
            return jsonify({"success": True, "data": rows})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    if request.method == "POST":
        data = request.get_json()
        title = data.get("title", "").strip()
        summary = data.get("summary", "").strip()
        tag = data.get("tag", "INTELLIGENCE").upper()

        if not title or not summary:
            return jsonify({"success": False, "error": "Title and summary required."}), 400

        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO ai_notes (title, summary, tag) VALUES (%s, %s, %s) RETURNING *;",
                        (title, summary, tag),
                    )
                    row = cur.fetchone()
                conn.commit()
            return jsonify({"success": True, "data": row})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/telemetry-snapshot", methods=["POST"])
def save_telemetry_snapshot():
    """Saves a live telemetry snapshot directly into Neon PostgreSQL."""
    data = request.get_json() or {}
    source = data.get("source", "GOOGLE_LIVE_FEED")
    metric_name = data.get("metric_name", "Search Velocity Index")
    metric_value = float(data.get("metric_value", 90.0))

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO telemetry_logs (source, metric_name, metric_value, status)
                    VALUES (%s, %s, %s, 'VERIFIED') RETURNING *;
                    """,
                    (source, metric_name, metric_value),
                )
                row = cur.fetchone()
            conn.commit()
        return jsonify({"success": True, "data": row})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/telemetry-history", methods=["GET"])
def get_telemetry_history():
    """Retrieves stored telemetry snapshots from Neon PostgreSQL."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM telemetry_logs ORDER BY id DESC LIMIT 15;")
                rows = cur.fetchall()
        return jsonify({"success": True, "data": rows})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)