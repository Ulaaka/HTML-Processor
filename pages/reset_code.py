import dash, hmac
import dash_mantine_components as dmc

from dash import html, dcc, Input, Output, callback, State, no_update
from utils.helpers import send_reset_digits
from flask import session
from dash_iconify import DashIconify

from utils.helpers import check_email_validity, hash_code
from queries.query_connection import db
from queries.db_queries_duckdb import userQueries
from main.visual import (
    create_button,
    create_pin_input,
    create_time_interval,
    create_text_input,
    create_text_link,
    create_paper
)

DIGITS_SIZE = 4

dash.register_page(__name__, path="/reset_code", name="Reset Code")

def layout():
    content = [
        create_text_input("reset_email", "Email address", "Enter your email here"),
        create_time_interval("countdown_interval"),
        html.Br(),
        dmc.Center(dmc.Text(id="countdown_text")),
        html.Br(),
        dmc.Center(
            create_pin_input("pin_input")
        ),
        html.Br(),
        dmc.Group(
            grow=True,
            gap=15,
            mb=20,
            children=[
                create_button("resend_button", "Request Code", as_row=False),
                create_button("submit_button", "Submit", as_row=False)
            ]
        ),
        dmc.Text(id="reset_error", c="red", size="sm", ta="center", mt=12),
        create_text_link("Go back to Login?", "Sign in", "/login")
    ]


    return dmc.Center(
        children=[
            create_paper(content, 520)
        ],
        mih="100vh",
        p="md"
    )


@callback(
    Output("resend_button", "disabled"),
    Output("countdown_text", "children"),
    Input("countdown_interval", "n_intervals"),
    prevent_initial_call=True
)
def countdown(time):
    remaining = max(60 - time, 0)

    if remaining == 0:
        return False, "You can now request code now"

    return True, f"Remaining time: {remaining} seconds"


@callback(
    Output("reset_error", "children"),
    Output("countdown_interval", "n_intervals"),
    Output("countdown_interval", "disabled"),
    Input("resend_button", "n_clicks"),
    State("reset_email", "value"),
    prevent_initial_call=True
)
def send_code(n_clicks, user_email):
    query = userQueries(db)

    if not n_clicks:
        return no_update, no_update, no_update

    if not check_email_validity(user_email):
         return "Invalid Email", no_update, no_update

    if not query.get_user_info_by_email(user_email):
         return "Email is not registered", no_update, no_update

    code = send_reset_digits(DIGITS_SIZE, user_email)

    if not code:
        return "Could not send the code", no_update, no_update
    else:
        session.pop("verified_email", None)
        session["reset_email"] = user_email
        session["code_hash"] = hash_code(user_email, code)
        return "", 0, False


@callback(
    Output("url", "pathname", allow_duplicate=True),
    Output("reset_error", "children", allow_duplicate=True),
    Input("submit_button", "n_clicks"),
    State("pin_input", "value"),
    prevent_initial_call=True
)
def handle_pin(n_clicks, entered_value):
    if not n_clicks:
        return no_update, no_update

    if not entered_value:
        return no_update, "Field is empty"

    if len(entered_value) != DIGITS_SIZE:
        return no_update, "Entered code is incomplete"

    email = session.get("reset_email")
    code_hash = session.get("code_hash")

    if not email or not code_hash:
        return no_update, "Please request a code first"

    if not hmac.compare_digest(code_hash, hash_code(email, entered_value)):
        return no_update, "Incorrect code."

    session.pop("code_hash", None)
    session["verified_email"] = email

    return "/reset_password", ""