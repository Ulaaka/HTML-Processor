import dash
import dash_mantine_components as dmc

from dash import callback, Output, Input, no_update, State
from dash_social_signin import build_container
from decouple import config
from flask import session
from werkzeug.security import check_password_hash

from utils.helpers import check_email_validity
from queries.duckdb import userQueries
from queries.query_connection import db
from visual import (
    create_button,
    create_password_input,
    create_text_input,
    create_text_link,
    create_paper
)

dash.register_page(__name__, path="/login", name="Login")

BASE_URL = config("BASE_URL").rstrip("/")

ERRORS = {
    "failed": "Social sign-in failed. Please try again.",
    "unverified": "That account has no verified email address.",
    "no_account": "No account uses that email. Create one first.",
}

SOCIAL_CONFIG = {
    "providers": {
        "google": {
            "clientId": config("GOOGLE_CLIENT_ID"),
            "redirectUri": f"{BASE_URL}/authentication/callback?provider=google",
            "authUrl": f"{BASE_URL}/authentication/start",
            "extraParams": {"provider": "google"},
            "scope": "openid email profile",
        }
    }
}


def layout(error=None, **kwargs):
    content = [
        dmc.Text("Sign in", size="30px", fw=800, ta="center", mb=5),
        dmc.Text("Sign in to see your dashboard", c="dimmed", size="sm", ta="center", mb=30),
        create_text_input(id="login_email", label="Email address", placeholder="Enter your email"),
        create_password_input(id="login_password", label="Password", placeholder="Enter your password"),
        create_button("login_button", "Sign in", as_row=False),
        dmc.Text(ERRORS.get(error, ""), id="login_error", c="red", size="sm", ta="center", mt=12),
        dmc.Divider(label="or", labelPosition="center", my="md"),
        build_container(SOCIAL_CONFIG, id="social-signin"),
        create_text_link("Don't have an account? ", "Create an account", "/register"),
        create_text_link("Forgot your password? ", "Reset Password", "/reset_code"),
    ]
    return dmc.Center(create_paper(content, maw=460), mih="100vh", p="md")


@callback(
    Output("url", "pathname", allow_duplicate=True),
    Output("login_error", "children"),
    Input("login_button", "n_clicks"),
    State("login_email", "value"),
    State("login_password", "value"),
    prevent_initial_call=True,
)
def handle_login(n_clicks, email, password):
    query = userQueries(db)

    if not n_clicks:
        return no_update, no_update
    if password:
        password = password.strip()

    if email:
        email = email.strip().lower()

    if not check_email_validity(email):
        return no_update, "Invalid Email"

    if not all([email, password]):
        return no_update, "Enter All Fields"

    result = query.get_user_info_by_email(email)
    if not result:
        return no_update, "Unregistered Email"

    first_name, last_name, password_hashed, user_email, user_id = result
    if not check_password_hash(password_hashed, password):
        return no_update, "Invalid Password"

    session["logged_in"] = True
    session["user_info"] = [first_name, last_name, user_email, int(user_id)]

    return "/upload", ""