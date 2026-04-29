from flask import Blueprint, request, jsonify
from app.services.shoe_service import (
    get_all_shoes,
    get_shoe_by_id,
    chat_with_ai,
    get_chat_history,
    clear_chat_history,
)

shoe_bp = Blueprint("shoe", __name__)


@shoe_bp.route("/", methods=["GET"])
def index():
    return jsonify({
        "message": "Sole AI — Shoe Advisor API berjalan!",
        "developer": "Andre Christian Saragih — IFS23026",
        "endpoints": {
            "POST /auth/login":              "Login",
            "POST /auth/logout":             "Logout",
            "GET  /auth/me":                 "Info user aktif",
            "GET  /shoes":                   "Katalog sepatu (page, per_page, category, search)",
            "GET  /shoes/<id>":              "Detail sepatu",
            "POST /chat":                    "Kirim pesan ke AI Shoe Advisor",
            "GET  /chat/history/<session>":  "Riwayat percakapan",
            "DELETE /chat/history/<session>":"Hapus riwayat percakapan",
        }
    })


# ── KATALOG ────────────────────────────────────────────────────────
@shoe_bp.route("/shoes", methods=["GET"])
def list_shoes():
    page     = request.args.get("page",     default=1,   type=int)
    per_page = request.args.get("per_page", default=10,  type=int)
    category = request.args.get("category", default=None)
    search   = request.args.get("search",   default=None)

    per_page = min(per_page, 50)

    data = get_all_shoes(page=page, per_page=per_page,
                         category=category, search=search)
    return jsonify(data)


@shoe_bp.route("/shoes/<int:shoe_id>", methods=["GET"])
def detail_shoe(shoe_id):
    shoe = get_shoe_by_id(shoe_id)
    if shoe is None:
        return jsonify({"error": "Sepatu tidak ditemukan"}), 404
    return jsonify(shoe)


# ── AI CHAT ────────────────────────────────────────────────────────
@shoe_bp.route("/chat", methods=["POST"])
def chat():
    """
    POST /chat
    Body: { "session_id": "uuid-xxx", "message": "..." }
    session_id dipakai sebagai penanda sesi percakapan per user.
    """
    data       = request.get_json(silent=True) or {}
    session_id = data.get("session_id", "").strip()
    message    = data.get("message", "").strip()

    if not session_id:
        return jsonify({"error": "session_id wajib diisi"}), 400
    if not message:
        return jsonify({"error": "message wajib diisi"}), 400

    try:
        reply = chat_with_ai(session_id, message)
        return jsonify({
            "session_id": session_id,
            "role":       "assistant",
            "message":    reply,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@shoe_bp.route("/chat/history/<session_id>", methods=["GET"])
def history(session_id):
    return jsonify(get_chat_history(session_id))


@shoe_bp.route("/chat/history/<session_id>", methods=["DELETE"])
def clear_history(session_id):
    clear_chat_history(session_id)
    return jsonify({"message": "Riwayat percakapan dihapus"})
