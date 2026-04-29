from flask import Blueprint, request, jsonify, session
from app.services.auth_service import login_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data     = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Username dan password wajib diisi"}), 400

    user = login_user(username, password)
    if user is None:
        return jsonify({"error": "Username atau password salah"}), 401

    session["user_id"]  = user["id"]
    session["username"] = user["username"]
    return jsonify({"message": "Login berhasil", "user": user})


@auth_bp.route("/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logout berhasil"})


@auth_bp.route("/auth/me", methods=["GET"])
def me():
    if "user_id" not in session:
        return jsonify({"error": "Belum login"}), 401
    return jsonify({"id": session["user_id"], "username": session["username"]})
