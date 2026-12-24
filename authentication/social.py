
import secrets
import requests

from decouple import config
from flask import Blueprint, redirect, request, session
from dash_social_signin import (
    build_authorize_url,
    build_pkce_challenge,
    build_pkce_verifier,
    verify_oauth_callback,
)

from queries.duckdb import userQueries
from queries.query_connection import db

social_auth = Blueprint("social_auth", __name__, url_prefix="/authentication")
BASE_URL = config("BASE_URL").rstrip("/")
CLIENT_ID = config("GOOGLE_CLIENT_ID")
CLIENT_SECRET = config("GOOGLE_CLIENT_SECRET")


@social_auth.route("/start")
def start():
    provider = request.args.get("provider", "google")
    scope = request.args.get("scope", "openid email profile")

    if provider != "google":
        return "Invalid provider", 400

    state = secrets.token_urlsafe(32)
    verifier = build_pkce_verifier()

    session[f"oauth_state:{provider}"] = state
    session[f"pkce_verifier:{provider}"] = verifier

    redirect_uri = f"{BASE_URL}/authentication/callback?provider={provider}"

    return redirect(build_authorize_url(
        provider=provider,
        client_id=CLIENT_ID,
        redirect_uri=redirect_uri,
        scope=scope,
        state=state,
        code_challenge=build_pkce_challenge(verifier),
    ))


@social_auth.route("/callback")
def callback():
    provider = request.args.get("provider")
    code = request.args.get("code")
    returned_state = request.args.get("state")

    if provider != "google" or not code:
        return redirect("/login?error=failed")

    expected_state = session.pop(f"oauth_state:{provider}", None)
    verifier = session.pop(f"pkce_verifier:{provider}", None)

    if not expected_state or returned_state != expected_state or not verifier:
        return redirect("/login?error=failed")

    redirect_uri = f"{BASE_URL}/authentication/callback?provider={provider}"

    try:
        _, userinfo = verify_oauth_callback(
            provider=provider,
            code=code,
            redirect_uri=redirect_uri,
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            code_verifier=verifier,
        )
    except requests.RequestException:
        return redirect("/login?error=failed")

    if not userinfo or not userinfo.get("email") or not userinfo.get("email_verified"):
        return redirect("/login?error=unverified")

    result = userQueries(db).get_user_info_by_email(
        userinfo["email"].strip().lower()
    )

    if not result:
        return redirect("/login?error=no_account")

    first_name, last_name, _, user_email, user_id = result

    session.clear()
    session["logged_in"] = True
    session["user_info"] = [
        first_name, last_name, user_email, int(user_id)
    ]

    return redirect("/upload")
