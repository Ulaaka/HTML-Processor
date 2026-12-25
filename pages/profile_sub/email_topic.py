import hmac
import time
import dash_mantine_components as dmc

from dash import html, callback, Input, Output, State, no_update
from flask import session

from queries.duckdb import userQueries
from queries.query_connection import db
from werkzeug.security import check_password_hash
from .profile_user import get_current_user
from utils.helpers import (
    check_email_validity,
    send_reset_digits,
    hash_code
)
from visual import (
    create_password_input,
    create_countdown,
    create_error_text,
    create_text_input,
    create_button,
    create_time_interval,
    create_pin_input
)


DIGITS_SIZE = 4
CODE_LIFETIME_SECONDS = 10 * 60
MAX_ATTEMPTS = 5

PENDING_CHANGES = {}


def email_layout():
    user = get_current_user()

    return html.Div([
        dmc.Text("Change email", size="xl", fw=700, mb=15),
        dmc.Text(user["email"] if user else "", id="email", size="sm",
                 c="dimmed", mb=10),
        create_text_input("new_email", "New Email", "Enter your new email"),
        create_password_input("email_password", "Current Password",
                       "Enter your current password"),
        create_button("email_code_button", "Request Code", as_row=False),
        create_time_interval("email_countdown_interval"),
        dmc.Text(id="email_countdown_text", size="sm", c="dimmed",
                 ta="center", my=12),
        dmc.Center(
            create_pin_input("email_pin_input"),
            mb=20
        ),
        create_button("update_email_button", "Update Email", as_row=False),
        html.Div(id="email_message")
    ])


callback(
    Output("email_code_button", "disabled"),
    Output("email_countdown_text", "children"),
    Input("email_countdown_interval", "n_intervals"),
    prevent_initial_call=True
)(create_countdown)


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

    query = userQueries(db)
    if not n_clicks:
        return no_update, no_update, no_update

    user = get_current_user()

    if not user:
        return create_error_text("Log in to change your email", outputs=3)

    new_email = (new_email or "").strip().lower()

    if not new_email or not check_email_validity(new_email):
        return create_error_text("Invalid Email", outputs=3)

    if not password or not check_password_hash(user["password_hashed"], password):
        return create_error_text("Password Invalid", outputs=3)

    if query.get_user_info_by_email(new_email):
        return create_error_text("Email is already registered", outputs=3)

    code = send_reset_digits(DIGITS_SIZE, new_email)

    if not code:
        return create_error_text("Could not send the code", outputs=3)

    PENDING_CHANGES[user["user_id"]] = {
        "email": new_email,
        "code_hash": hash_code(new_email, code),
        "expires_at": time.time() + CODE_LIFETIME_SECONDS,
        "attempts": 0,
    }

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
        return create_error_text("Log in to change your email", outputs=2)

    if not entered_value or len(entered_value) != DIGITS_SIZE:
        return create_error_text("Entered code is incomplete", outputs=2)

    pending = PENDING_CHANGES.get(user["user_id"])

    if not pending:
        return create_error_text("Please request a code first", outputs=2)

    if time.time() > pending["expires_at"]:
        PENDING_CHANGES.pop(user["user_id"], None)
        return create_error_text("Code expired. Request a new one.", outputs=2)

    pending["attempts"] += 1

    if pending["attempts"] > MAX_ATTEMPTS:
        PENDING_CHANGES.pop(user["user_id"], None)
        return create_error_text("Too many attempts. Request a new code.",
                                 outputs=2)

    new_email = pending["email"]

    if not hmac.compare_digest(pending["code_hash"],
                               hash_code(new_email, entered_value)):
        return create_error_text("Incorrect code.", outputs=2)

    query = userQueries(db)

    if query.get_user_info_by_email(new_email):
        return create_error_text("Registered email", outputs=2)

    try:
        query.update_email(user_id=user["user_id"], email=new_email)
    except Exception as e:
        return create_error_text(f"Update Unsuccessful: {e}", outputs=2)

    user_info = list(session["user_info"])
    user_info[-2] = new_email
    session["user_info"] = user_info

    PENDING_CHANGES.pop(user["user_id"], None)

    updated = dmc.Text("Email Updated", c="green", size="sm", ta="center", mt=12)
    return updated, new_email