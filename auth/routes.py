from flask import Blueprint, redirect, request, session
import requests
from config import *

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login")
def login():
    auth_url = (
        f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/auth"
        f"?client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
    )
    return redirect(auth_url)


@auth_bp.route("/callback")
def callback():
    code = request.args.get("code")

    token_url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    }

    response = requests.post(token_url, data=data)
    token_json = response.json()

    session["access_token"] = token_json.get("access_token")
    session["refresh_token"] = token_json.get("refresh_token")
    session["id_token"] = token_json.get("id_token")

    return redirect("/")


@auth_bp.route("/logout")
def logout():
    id_token = session.get("id_token")

    session.clear()

    if not id_token:
        return redirect("/")

    logout_url = (
        f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/logout"
        f"?post_logout_redirect_uri=http://localhost:5000"
        f"&id_token_hint={id_token}"
    )

    return redirect(logout_url)
