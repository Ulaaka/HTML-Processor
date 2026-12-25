
import secrets, requests
from decouple import config
from flask import Blueprint, redirect, request, session
from queries.duckdb import userQueries
from queries.query_connection import db
from dash_social_signin import (
    build_authorize_url,
    build_pkce_challenge,
    build_pkce_verifier,
    verify_oauth_callback
)

social_auth = Blueprint("social_auth", __name__, url_prefix="/authentication")
BASE_URL = config("BASE_URL").rstrip("/")

CLIENT_ID = config("GOOGLE_CLIENT_ID")
CLIENT_SECRET = config("GOOGLE_CLIENT_SECRET")

ERRORS =  {
    "provider" : "Unsupported provider",
    "state" : "Invalid State",
    "auth" : "Missing authentication code",
    "pkce" : "Invalid PKCE verifier",
    "user_info" : "Unverified or Invalid email",
    "load" : "Email load failed"
}

@social_auth.route("start",  methods=["GET", "POST"])
def start():
    provider = request.args.get("provider", "google")

    if provider not in ["google"]:
        return ERRORS.get("provider", ""), 400

    redirect_uri = f"{BASE_URL}/authentication/callback?provider={provider}"

    state = secrets.token_urlsafe(16)
    session[f"oauth_state:{provider}"] = state
    verifier = build_pkce_verifier()
    session[f"pkce_verifier:{provider}"] = verifier
    challenge = build_pkce_challenge(verifier)

    # can be found in dash-social-signin.js defaults
    scope = "openid email profile"

    auth_url = build_authorize_url(
        provider=provider,
        client_id=CLIENT_ID,
        redirect_uri=redirect_uri,
        scope=scope,
        state=state,
        code_challenge = challenge
    )
    return redirect(auth_url)

@social_auth.route("callback",  methods=["GET", "POST"])
def callback():
    query = userQueries(db)

    get_param = lambda k: request.args.get(k) or request.form.get(k)
    provider =get_param("provider")

    if provider not in ["google"]:
        return ERRORS.get("provider", ""), 400

    code = get_param("code")

    if not code:
        return ERRORS.get("auth", ""), 400

    returned_state = get_param("state")
    expected_state = session.pop(f"oauth_state:{provider}", None)

    if not expected_state or returned_state != expected_state:
        return ERRORS.get("state", ""), 400

    code_verifier = session.pop(f"pkce_verifier:{provider}", None)

    if not code_verifier:
        return ERRORS.get("pkce", ""), 400

    redirect_uri = f"{BASE_URL}/authentication/callback?provider={provider}"

    tokens, user_info = verify_oauth_callback(
        provider=provider,
        code=code,
        redirect_uri=redirect_uri,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        code_verifier=code_verifier
    )

    if not all([user_info, user_info.get("email"), user_info.get("email_verified") is True]):
        return ERRORS.get("user_info", ""), 400

    user_email = user_info["email"].strip().lower()
    result = query.get_user_info_by_email(user_email)

    if not result:
        return ERRORS.get("load"), 400

    first_name, last_name, password_hashed, user_email, user_id = result

    session.clear()

    session["logged_in"] = True
    session["user_info"] = [first_name, last_name, user_email, int(user_id)]

    return redirect("/upload")
