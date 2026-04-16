from flask import Blueprint, jsonify, request
from database.models import get_all_violations, get_violation_by_id, delete_violation

violations_bp = Blueprint("violations", __name__)


@violations_bp.route("/api/violations", methods=["GET"])
def list_violations():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 20))
    search = request.args.get("search", "").strip() or None

    rows, total = get_all_violations(page=page, per_page=per_page, search=search)
    return jsonify({
        "violations": rows,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": max(1, (total + per_page - 1) // per_page),
    })


@violations_bp.route("/api/violations/<int:vid>", methods=["GET"])
def get_violation(vid):
    row = get_violation_by_id(vid)
    if row is None:
        return jsonify({"error": "Not found"}), 404
    return jsonify(row)


@violations_bp.route("/api/violations/<int:vid>", methods=["DELETE"])
def remove_violation(vid):
    delete_violation(vid)
    return jsonify({"status": "deleted"})
