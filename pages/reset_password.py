import dash
import dash_mantine_components as dmc

from dash import callback, Output, Input, no_update, State
from flask import session
from werkzeug.security import generate_password_hash

from utils.helpers import check_email_validity, check_password_safety
from queries.db_queries_duckdb import  userQueries
from queries.query_connection import db
from main.visual import (
    create_button,
    create_password_input,
    create_text_link,
    create_paper
)
dash.register_page(__name__, path="/reset_password", name="Reset Password")

content = [
    dmc.Text("Reset Password", size="30px", fw=800, ta="center", mb=5),
    create_password_input("new_password", "New Password","Enter your new password here"),
    create_password_input("new_password_verify", "Password", "Enter your new password again here"),
    create_button("reset_password_button", "Submit", as_row=False),
    dmc.Text(id="reset_password_error", c="red", size="sm", ta="center", mt=12),
    create_text_link("Don't want to reset password ", "Create an account", "/login")
]

layout = dmc.Center(
    create_paper(content, 460),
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
    email = session.get("verified_email")

    query = userQueries(db)
    password_req_str = """The password must be at least 8 characters and should include a combination of numbers,
    letters and special characters (!$@%)"""

    if not n_clicks:
        return no_update, no_update

    if not check_email_validity(email):
         return no_update, "Invalid Email"

    result= query.get_user_info_by_email(email)

    if not result:
        return no_update, "Unregistered Email"

    if not all([password, password_verify]):
        return no_update, "Enter All Fields"

    if not check_password_safety(password):
        return no_update, password_req_str

    if password != password_verify:
        return no_update, "Passwords don't match"

    hashed_pass = generate_password_hash(password, method="pbkdf2:sha256")

    query.update_password(user_id=result[-1], hashed_password=hashed_pass)

    session.pop("verified_email", None)

    return "/login", ""


