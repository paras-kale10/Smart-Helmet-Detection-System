"""
Smart Traffic Helmet Violation Detection System
Flask Application Entry Point
"""
import os
import sys

# Add the backend directory to path so imports work correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS

from database.models import init_db
from routes.violations import violations_bp
from routes.feed import feed_bp
from routes.stats import stats_bp
from simulator.traffic_simulator import start_simulator
from config import IMAGE_DIR

app = Flask(__name__, static_folder="static")
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Register blueprints
app.register_blueprint(violations_bp)
app.register_blueprint(feed_bp)
app.register_blueprint(stats_bp)


@app.route("/static/violation_images/<path:filename>")
def serve_image(filename):
    """Serve violation images."""
    return send_from_directory(IMAGE_DIR, filename)


@app.route("/health")
def health():
    return {"status": "ok", "service": "Smart Helmet Violation Detection API"}


if __name__ == "__main__":
    # Initialize database
    init_db()
    print("[App] Database initialized")

    # Ensure image directory exists
    os.makedirs(IMAGE_DIR, exist_ok=True)
    print(f"[App] Image directory: {IMAGE_DIR}")

    # Start background simulator
    start_simulator()
    print("[App] Simulation engine started")

    print("[App] Starting Flask server on http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
