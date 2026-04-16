from flask import Blueprint, jsonify
from database.models import get_stats

stats_bp = Blueprint("stats", __name__)


@stats_bp.route("/api/stats", methods=["GET"])
def statistics():
    data = get_stats()
    return jsonify(data)
