import dash
from dash import html, dcc, callback, Output, Input, State, no_update
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from werkzeug.security import generate_password_hash
from queries.query_connection import db
from queries.db_queries_duckdb import QueryProcessorDuck
from utils.helpers import check_email_validity, check_password_safety
dash.register_page(__name__, path="/register", name="Register")

content = [
    dmc.Text("Create account", size="30px", fw=800, ta="center", mb=5),
    dmc.Text("Sign up and see your insights", c="dimmed", size="sm", ta="center", mb=30),
    dmc.Group(grow=True, gap=15, mb=20,
        children=[
            dmc.TextInput(id="register_first_name", label="First name", placeholder="Enter your first name here",
                        required=True, size="md"),
            dmc.TextInput(id="register_last_name", label="Last name", placeholder="Enter your last name here",
                        required=True, size="md")
        ]),
    dmc.TextInput(
        id="register_email", label="Email address", placeholder="Enter your email here",
        required=True, size="md", mb=20,
        leftSection=DashIconify(icon="ic:round-alternate-email", width=20)
    ),
    dmc.PasswordInput(
        id="register_password", label="Password", placeholder="Create your password here",
        required=True, size="md", mb=25,
        leftSection= DashIconify(icon="bi:shield-lock", width=20)
    ),
    html.Button("Sign up", type="button", n_clicks=0, id="register_button", className="login-button"),
    dmc.Text(id="register_error", c="red", size="sm", ta="center", mt=12),
    dmc.Text(
        [
            "Already have an account? ",
            dcc.Link("Sign in", href="/login")
        ],
        c="dimmed", size="sm", ta="center", mt=25
    )
]
layout = dmc.Center(
    dmc.Paper(
        shadow="lg",
        p=45,
        radius="lg",
        w="100%",
        maw=520,
        children=content
    ),
    mih="100vh",
    p="md"
)

@callback(
    Output("url", "pathname", allow_duplicate=True),
    Output("register_error", "children"),
    Input("register_button", "n_clicks"),
    State("register_first_name", "value"),
    State("register_last_name", "value"),
    State("register_email", "value"),
    State("register_password", "value"),
    prevent_initial_call=True,
)
def handle_register(n_clicks, first_name, last_name, email, password):
    query = QueryProcessorDuck(db)

    password_req_str = """The password must be at least 8 characters and should include a combination of numbers,
    letters and special characters (!$@%)"""

    if not n_clicks:
        return no_update, no_update

    if not check_email_validity(email):
         return no_update, "Invalid Email"

    if not check_password_safety(password):
        return no_update, password_req_str

    if not all([first_name, last_name, email, password]):
        return no_update, "Enter All Fields"

    if query.get_user_info(email):
        return no_update, "An account with that email already exists."

    hashed_pass = generate_password_hash(password, method="pbkdf2:sha256")

    # insert user info
    query.insert_users(first_name, last_name, hashed_pass, email)
    return "/login", ""