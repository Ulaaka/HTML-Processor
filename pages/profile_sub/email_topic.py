import hmac
import dash_mantine_components as dmc

from dash import html, dcc, callback, Input, Output, State, no_update
from dash_iconify import DashIconify
from flask import session

from utils.helpers import check_email_validity, send_reset_digits, hash_code
from queries.db_queries_duckdb import userQueries
from queries.query_connection import db
from main.visual import password_input, countdown, error
from werkzeug.security import check_password_hash
from .profile_user import get_current_user

DIGITS_SIZE = 4
LEAP = 1000


def email_layout():
    return html.Div([
        dmc.Text("Change email", size="xl", fw=700, mb=15),
        dmc.TextInput(
            id="new_email", label="New Email", placeholder="Enter your new email",
            size="md", mb=20,
            leftSection=DashIconify(icon="ic:round-alternate-email", width=20)
        ),
        password_input("email_password", "Current Password",
                       "Enter your current password"),
        html.Button("Request Code", id="email_code_button", n_clicks=0,
                    type="button", className="login-button"),
        dcc.Interval(id="email_countdown_interval", interval=LEAP,
                     n_intervals=0, disabled=True),
        dmc.Text(id="email_countdown_text", size="sm", c="dimmed",
                 ta="center", my=12),
        dmc.Center(
            dmc.PinInput(id="email_pin_input", length=DIGITS_SIZE, type="number",
                         oneTimeCode=True, **{"aria-label": "One Time Code"}),
            mb=20
        ),
        html.Button("Update Email", id="update_email_button", n_clicks=0,
                    type="button", className="login-button"),
        html.Div(id="email_message")
    ])


callback(
    Output("email_code_button", "disabled"),
    Output("email_countdown_text", "children"),
    Input("email_countdown_interval", "n_intervals"),
    prevent_initial_call=True
)(countdown)


@callback(
    Output("email_message", "children"),
    Output("email_countdown_interval", "n_intervals"),
    Output("email_countdown_interval", "disabled"),
    Input("email_code_button", "n_clicks"),
    State("new_email", "value"),
    State("email_password", "value"),
    prevent_initial_call=True
)
def send_email_code(n_clicks, new_email, password):
    if not n_clicks:
        return no_update, no_update, no_update

    user = get_current_user()

    if not user:
        return error("Log in to change your email")

    new_email = (new_email or "").strip().lower()

    if not new_email or not check_email_validity(new_email):
        return error("Invalid Email")

    if not password or not check_password_hash(user["password_hashed"], password):
        return error("Password Invalid")

    if userQueries(db).get_user_info_by_email(new_email):
        return error("Email is already registered")

    code = send_reset_digits(DIGITS_SIZE, new_email)

    if not code:
        return error("Could not send the code")

    session["new_email"] = new_email
    session["email_code_hash"] = hash_code(new_email, code)

    sent = dmc.Text("Code sent to your new email", c="green", size="sm",
                    ta="center", mt=12)
    return sent, 0, False


@callback(
    Output("email_message", "children", allow_duplicate=True),
    Output("email", "children"),
    Input("update_email_button", "n_clicks"),
    State("email_pin_input", "value"),
    prevent_initial_call=True
)
def handle_email_pin(n_clicks, entered_value):
    if not n_clicks:
        return no_update, no_update

    user = get_current_user()

    if not user:
        return error("Log in to change your email", outputs=2)

    if not entered_value or len(entered_value) != DIGITS_SIZE:
        return error("Entered code is incomplete", outputs=2)

    new_email = session.get("new_email")
    code_hash = session.get("email_code_hash")

    if not new_email or not code_hash:
        return error("Please request a code first", outputs=2)

    if not hmac.compare_digest(code_hash, hash_code(new_email, entered_value)):
        return error("Incorrect code.", outputs=2)

    query = userQueries(db)

    if query.get_user_info_by_email(new_email):
        return error("Registered email", outputs=2)

    try:
        query.update_email(user_id=user["user_id"], email=new_email)
    except Exception as e:
        return error(f"Update Unsuccessful: {e}", outputs=2)

    user_info = list(session["user_info"])
    user_info[-2] = new_email
    session["user_info"] = user_info

    session.pop("new_email", None)
    session.pop("email_code_hash", None)

    updated = dmc.Text("Email Updated", c="green", size="sm", ta="center", mt=12)
    return updated, new_email
