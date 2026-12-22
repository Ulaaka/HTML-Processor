import dash
from dash import html, dcc, Input, Output, callback, State, no_update
import dash_mantine_components as dmc
from utils.helpers import send_reset_digits
from flask import session, current_app
from dash_iconify import DashIconify
from utils.helpers import check_email_validity
from queries.query_connection import db
from queries.db_queries_duckdb import QueryProcessorDuck
import hmac

DIGITS_SIZE = 4
LEAP = 1000

dash.register_page(__name__, path="/reset_code", name="Reset Code")


def hash_code(email, code):
    key = str(current_app.secret_key).encode()
    return hmac.new(key, f"{email}:{code}".encode(), "sha256").hexdigest()


def layout():
    content = [
        dmc.TextInput(
            id="reset_email", label="Email address", placeholder="Enter your email here",
            required=True, size="md", mb=20,
            leftSection= DashIconify(icon="ic:round-alternate-email", width=20)
        ),
        dcc.Interval(
            id="countdown_interval",
            interval=LEAP,
            n_intervals=0,
            disabled=True
        ),
        html.Br(),
        dmc.Center(dmc.Text(id="countdown_text")),
        html.Br(),
        dmc.Center(
            dmc.PinInput(
                id="pin_input",
                length=DIGITS_SIZE,
                type="number",
                oneTimeCode=True,
                **{"aria-label": "One Time Code"}
            )
        ),
        html.Br(),
        dmc.Group(
            grow=True,
            gap=15,
            mb=20,
            children=[
                html.Button(
                    "Request Code",
                    id="resend_button",
                    n_clicks=0,
                    disabled=False,
                    className="login-button"
                ),
                html.Button(
                    "Submit",
                    id="submit_button",
                    n_clicks=0,
                    className="login-button"
                )
            ]
        ),
        dmc.Text(id="reset_error", c="red", size="sm", ta="center", mt=12),
        dmc.Text(
            [
                "Go back to Login?",
                dcc.Link("Sign in", href="/login")
            ],
            c="dimmed",
            size="sm",
            ta="center",
            mt=25
        )
    ]


    return dmc.Center(
        children=[
            dmc.Paper(shadow="lg", p=45, radius="lg", w="100%", maw=520, children=content)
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
    query = QueryProcessorDuck(db, user_email)

    if not n_clicks:
        return no_update, no_update, no_update

    if not check_email_validity(user_email):
         return "Invalid Email", no_update, no_update

    if not query.get_user_info():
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