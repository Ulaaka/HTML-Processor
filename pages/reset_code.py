import dash
from dash import html, dcc, Input, Output, callback, State, no_update
import dash_mantine_components as dmc
from utils.helpers import send_reset_digits
from flask import session
from dash_iconify import DashIconify


DIGITS_SIZE = 4
LEAP = 1000

dash.register_page(__name__, path="/reset_code", name="Reset Code")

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
        dmc.Text(id="countdown_text"),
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
            dcc.Store(id="code_store", storage_type="memory"),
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
    Output("code_store", "data"),
    Output("reset_error", "children"),
    Output("countdown_interval", "n_intervals"),
    Output("countdown_interval", "disabled"),
    Input("resend_button", "n_clicks"),
    State("reset_email", "value"),
    prevent_initial_call=True
)
def send_code(n_clicks, user_email):
    if not n_clicks:
        return no_update, no_update, no_update, no_update

    code = send_reset_digits(DIGITS_SIZE, user_email)

    if not code:
        return no_update, "Could not send the code", no_update, no_update
    else:
        return code, "", 0, False


@callback(
    Output("url", "pathname", allow_duplicate=True),
    Output("reset_error", "children", allow_duplicate=True),
    Input("submit_button", "n_clicks"),
    State("code_store", "data"),
    State("pin_input", "value"),
    prevent_initial_call=True
)
def handle_pin(n_clicks, stored_value, entered_value):
    if not n_clicks:
        return no_update, no_update

    if not entered_value:
        return no_update, "Field is empty"

    if len(entered_value) != DIGITS_SIZE:
        return no_update, "Entered code is incomplete"


    if str(stored_value) != str(entered_value):
        return no_update, "Incorrect code."

    return "/register", ""