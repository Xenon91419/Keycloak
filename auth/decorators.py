from functools import wraps
from flask import session, redirect, request
import jwt
from jwt import PyJWKClient
from config import *

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        token = session.get("access_token")

        if not token:
            return redirect("/login")

        try:
            jwks_url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/certs"
            jwk_client = PyJWKClient(jwks_url)
            signing_key = jwk_client.get_signing_key_from_jwt(token)

            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                options={"verify_aud": False}
            )

            request.user = claims

        except Exception:
            return redirect("/login")

        return f(*args, **kwargs)

    return decorated


def require_role(role):
    def wrapper(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            roles = request.user.get("realm_access", {}).get("roles", [])

            if role not in roles:
                return {"error": "Forbidden"}, 403

            return f(*args, **kwargs)

        return decorated
    return wrapper
