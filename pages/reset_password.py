import dash
from dash import html, dcc, callback, Output, Input, no_update, State
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from flask import session
from werkzeug.security import check_password_hash, generate_password_hash
from utils.helpers import check_email_validity, check_password_safety
from queries.db_queries_duckdb import QueryProcessorDuck
from queries.query_connection import db

# based on this https://github.com/leberber/google-auth-flask-session/tree/main
dash.register_page(__name__, path="/reset_password", name="Reset Password")

content = [
    dmc.Text("Reset Password", size="30px", fw=800, ta="center", mb=5),
    dmc.PasswordInput(
        id="new_password", label="New Password", placeholder="Enter your new password here",
        required=True, size="md", mb=25,
        leftSection= DashIconify(icon="bi:shield-lock", width=20)
    ),
    dmc.PasswordInput(
        id="new_password_verify", label="Password", placeholder="Enter your new password again here",
        required=True, size="md", mb=25,
        leftSection= DashIconify(icon="bi:shield-lock", width=20)
    ),
    html.Button("Submit", type="button", n_clicks=0, id="reset_password_button",
                className="login-button"),
    dmc.Text(id="reset_password_error", c="red", size="sm", ta="center", mt=12),
    dmc.Text(
        ["Don't want to reset password ",
            dcc.Link("Create an account", href="/login")],
        c="dimmed", size="sm", ta="center", mt=25
    )
]

layout = dmc.Center(
    dmc.Paper(
        shadow="lg",
        p=45,
        radius="lg",
        w="100%",
        maw=460,
        children=content
    ),
    mih="100vh",
    p="md"
)

@callback(
    Output("url", "pathname", allow_duplicate=True),
    Output("reset_password_error", "children"),
    Input("reset_password_button", "n_clicks"), 
    State("new_password", "value"),
    State("new_password_verify", "value"),
    prevent_initial_call=True,
)
def handle_login(n_clicks, password, password_verify):
    query = QueryProcessorDuck(db)
    password_req_str = """The password must be at least 8 characters and should include a combination of numbers,
    letters and special characters (!$@%)"""

    email = session.get("verified_email")

    if not n_clicks:
        return no_update, no_update

    if not check_email_validity(email):
         return no_update, "Invalid Email"

    result = query.get_user_info(email)

    if not result:
        return no_update, "Unregistered Email"

    if not all([email, password, password_verify]):
        return no_update, "Enter All Fields"

    if not check_password_safety(password):
        return no_update, password_req_str

    if password != password_verify:
        return no_update, "Passwords don't match"

    hashed_pass = generate_password_hash(password, method="pbkdf2:sha256")

    query.update_user_password(email, hashed_pass)
    session.pop("verified_email", None)
    return "/login", ""


