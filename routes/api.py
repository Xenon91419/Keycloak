from flask import Blueprint, request
from auth.decorators import require_auth, require_role
from flask import render_template

api_bp = Blueprint("api", __name__)

@api_bp.route("/profile")
@require_auth
def profile_page():
    return render_template("profile.html")


@api_bp.route("/admin")
@require_auth
@require_role("admin")
def admin_page():
    return render_template("admin.html")


@api_bp.route("/api/data")
@require_auth
def get_data():
    return {
        "message": "Secure data",
        "user": request.user
    }

@api_bp.route("/api/admin-data")
@require_auth
@require_role("admin")
def admin_data():
    return {"message": "Admin data"}
