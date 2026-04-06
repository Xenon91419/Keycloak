def refresh_access_token():
    refresh_token = session.get("refresh_token")
    if not refresh_token:
        return None

    url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"
    data = {
        "grant_type": "refresh_token",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": refresh_token
    }

    response = requests.post(url, data=data).json()

    if "access_token" in response:
        session["access_token"] = response["access_token"]
        session["refresh_token"] = response["refresh_token"]
        return response["access_token"]

    return None
