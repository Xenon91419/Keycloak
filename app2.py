from flask import Flask, redirect, request, session
import requests
import base64
import json

app = Flask(__name__)
app.secret_key = "secret123"

KEYCLOAK_URL = "http://localhost:8080"
REALM = "iam-lab"
CLIENT_ID = "demo-app"
REDIRECT_URI = "http://localhost:5001/callback"
CLIENT_SECRET = "91QYqqah7ntem7fsm2TtepXCvQopSRBg"

from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTError
import requests

def refresh_access_token():
    refresh_token = session.get("refresh_token")
    if not refresh_token:
        return None

    token_url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"

    data = {
        "grant_type": "refresh_token",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": refresh_token
    }

    response = requests.post(token_url, data=data)
    token_json = response.json()

    if "access_token" in token_json:
        session["access_token"] = token_json["access_token"]
        session["refresh_token"] = token_json["refresh_token"]
        return token_json["access_token"]

    return None


def get_user_roles():
    access_token = session.get("access_token")
    if not access_token:
        return []

    try:
        certs_url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/certs"
        certs = requests.get(certs_url).json()
        public_key = certs["keys"][0]

        claims = jwt.decode(
            access_token,
            public_key,
            algorithms=["RS256"],
            audience="account",
            issuer=f"{KEYCLOAK_URL}/realms/{REALM}"
        )

        return claims.get("realm_access", {}).get("roles", [])

    except ExpiredSignatureError:
        print("Access token expired. Attempting refresh...")
        new_token = refresh_access_token()

        if not new_token:
            session.clear()
            return []

        return get_user_roles()

    except JWTError as e:
        print("Invalid token:", e)
        session.clear()
        return []

@app.route("/")
def index():
    roles = get_user_roles()

    if not roles:
        return redirect("/login")

    if "admin" in roles:
        return "👑 Admin Dashboard: Full access"
    elif "user" in roles:
        return "👤 User Dashboard: Limited access"
    else:
        return f"❌ Access denied. Roles found: {roles}", 403

@app.route("/admin")
def admin():
    roles = get_user_roles()
    print("ROLES FROM FUNCTION:", roles)

    if "admin" in roles:
        return "👑 Admin Dashboard: Full access"
    else:
        return "❌ Forbidden: Admins only", 403 

@app.route("/login")
def login():
    return redirect(
        f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/auth"
        f"?client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&scope=openid roles"
        f"&redirect_uri={REDIRECT_URI}"
    )
@app.route("/callback")
def callback():
    code = request.args.get("code")

    token_url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "client_id": CLIENT_ID,
        "client_secret": "91QYqqah7ntem7fsm2TtepXCvQopSRBg"
    }

    token_response = requests.post(token_url, data=data)
    token_json = token_response.json()

    session["access_token"] = token_json["access_token"]
    session["id_token"] = token_json["id_token"]
    session["refresh_token"] = token_json["refresh_token"]

    print("ACCESS TOKEN:")
    print(token_json["access_token"])

    return redirect("/")



@app.route("/logout")
def logout():
    id_token = session.get("id_token")

    session.clear()

    if not id_token:
        return redirect("http://localhost:5001")

    logout_url = (
        f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/logout"
        f"?post_logout_redirect_uri=http://localhost:5001"
        f"&id_token_hint={id_token}"
    )

    return redirect(logout_url)
    print("ID TOKEN:", session.get("id_token"))

if __name__ == "__main__":
    app.run(port=5001, debug=True)
