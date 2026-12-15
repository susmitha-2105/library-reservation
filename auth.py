from flask import Blueprint, jsonify, session

from ..services.auth_service import AuthService
from .helpers import current_user_id, json_body, login_required

bp = Blueprint("auth", __name__, url_prefix="/api")


@bp.post("/register")
def register():
    data = json_body()
    user = AuthService.register(data.get("name"), data.get("email"), data.get("password"))
    return jsonify(user.to_dict()), 201


@bp.post("/login")
def login():
    data = json_body()
    user = AuthService.login(data.get("email"), data.get("password"))
    session.clear()
    session["user_id"] = user.id
    session["role"] = user.role
    return jsonify(user.to_dict())


@bp.post("/logout")
@login_required
def logout():
    session.clear()
    return jsonify(message="Logged out")


@bp.get("/me")
@login_required
def me():
    return jsonify(AuthService.get(current_user_id()).to_dict())
