import dash
from dash import html, dcc, callback, Output, Input, no_update, State
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from flask import session
from werkzeug.security import check_password_hash
from utils.helpers import check_email_validity
from queries.db_queries_duckdb import QueryProcessorDuck
from queries.query_connection import db

# based on this https://github.com/leberber/google-auth-flask-session/tree/main
dash.register_page(__name__, path="/login", name="Login")

content = [
    dmc.Text("Sign in", size="30px", fw=800, ta="center", mb=5),
    dmc.Text("Sign in to see your dashboard", c="dimmed", size="sm", ta="center", mb=30),
    dmc.TextInput(
        id="login_email", label="Email address", placeholder="Enter your email",
        required=True, size="md", mb=20,
        leftSection= DashIconify(icon="ic:round-alternate-email", width=20)
    ),
    dmc.PasswordInput(
        id="login_password", label="Password", placeholder="Enter your password",
        required=True, size="md", mb=25,
        leftSection= DashIconify(icon="bi:shield-lock", width=20)
    ),
    html.Button("Sign in", type="button", n_clicks=0, id="login_button",
                className="login-button"),
    dmc.Text(id="login_error", c="red", size="sm", ta="center", mt=12),
    dmc.Text(
        ["Don't have an account? ",
            dcc.Link("Create an account", href="/register")],
        c="dimmed", size="sm", ta="center", mt=25
    ),
    dmc.Text(
        ["Forgot your password? ",
            dcc.Link("Reset Password", href="/reset_code")],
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
    Output("login_error", "children"),
    Input("login_button", "n_clicks"),
    State("login_email", "value"),
    State("login_password", "value"),
    prevent_initial_call=True,
)
def handle_login(n_clicks, email, password):
    query = QueryProcessorDuck(db, email)

    if not n_clicks:
        return no_update, no_update

    if not check_email_validity(email):
         return no_update, "Invalid Email"

    if not all([email, password]):
        return no_update, "Enter All Fields"

    result = query.get_user_info()
    if not result:
        return no_update, "Unregistered Email"

    first_name, last_name, password_hashed, user_email, user_id = result
    if not check_password_hash(password_hashed, password):
        return no_update, "Invalid Password"

    session["logged_in"] = True
    session["user_info"] = [first_name, last_name, user_email, int(user_id)]

    return "/upload", ""


