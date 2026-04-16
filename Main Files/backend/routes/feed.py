from flask import Blueprint, jsonify
from simulator.traffic_simulator import get_latest_events, is_running

feed_bp = Blueprint("feed", __name__)


@feed_bp.route("/api/feed/latest", methods=["GET"])
def latest_feed():
    events = get_latest_events(n=15)
    return jsonify({"events": events, "count": len(events)})


@feed_bp.route("/api/feed/status", methods=["GET"])
def feed_status():
    return jsonify({
        "simulation_running": is_running(),
        "mode": "simulation",
        "camera_id": "CAM-01",
        "location": "Urban Traffic Junction",
    })
