import dash
import dash_mantine_components as dmc

from dash import  callback, Output, Input, State, no_update
from werkzeug.security import generate_password_hash

from queries.query_connection import db
from queries.db_queries_duckdb import userQueries
from utils.helpers import check_email_validity, check_password_safety
from main.visual import (
    create_button,
    create_password_input,
    create_text_input,
    create_text_link,
    create_paper
)

dash.register_page(__name__, path="/register", name="Register")

content = [
    dmc.Text("Create account", size="30px", fw=800, ta="center", mb=5),
    dmc.Text("Sign up and see your insights", c="dimmed", size="sm", ta="center", mb=30),
    dmc.Group(grow=True, gap=15, mb=20,
        children=[
            create_text_input("register_first_name", "First name", "Enter your first name here"),
            create_text_input("register_last_name", "Last name", "Enter your last name here")
        ]),
    create_text_input("register_email", "Email address", "Enter your email here"),
    create_password_input("register_password", "Password", "Create your password here"),
    create_button("register_button", "Sign up", as_row=False),
    dmc.Text(id="register_error", c="red", size="sm", ta="center", mt=12),
    create_text_link("Already have an account? ", "Sign in", "/login")
]
layout = dmc.Center(
    create_paper(content, 520),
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
    query = userQueries(db)
    # normalise
    if password:
        password = password.strip()
    if email:
        email = email.strip().lower()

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

    if query.get_user_info_by_email(email):
        return no_update, "An account with that email already exists."

    hashed_pass = generate_password_hash(password, method="pbkdf2:sha256")

    query.insert_users(first_name, last_name, hashed_pass, email)
    return "/login", ""