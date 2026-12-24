import dash_mantine_components as dmc

from dash import html, callback, Input, Output, State, no_update
from werkzeug.security import check_password_hash, generate_password_hash

from utils.helpers import check_password_safety
from queries.db_queries_duckdb import userQueries
from queries.query_connection import db
from main.visual import password_input
from .profile_user import get_current_user

PASSWORD_RULES = (
    "The password must be at least 8 characters and should include a "
    "combination of numbers, letters and special characters (!$@%)"
)


def password_layout():
    return html.Div([
        dmc.Text("Change password", size="xl", fw=700, mb=15),
        password_input("old_password", "Old Password", "Enter your old password"),
        password_input("new_password_1", "New Password", "Enter your new password"),
        password_input("new_password_2", "Retype New Password",
                       "Enter your new password again"),
        html.Button("Update Password", id="update_password_button", n_clicks=0,
                    type="button", className="login-button"),
        html.Div(id="update_success")
    ])


@callback(
    Output("update_success", "children"),
    Input("update_password_button", "n_clicks"),
    Input("new_password_2", "n_submit"),
    State("old_password", "value"),
    State("new_password_1", "value"),
    State("new_password_2", "value"),
    prevent_initial_call=True
)
def change_password(n_clicks, submit, old_password, new_password_1, new_password_2):
    def message(text, colour="red"):
        return dmc.Text(text, c=colour, size="sm", ta="center", mt=12)

    if not (n_clicks or submit):
        return no_update

    user = get_current_user()

    if not user:
        return message("Log in to change your password")

    if not all([old_password, new_password_1, new_password_2]):
        return message("Enter All Fields")

    if not check_password_hash(user["password_hashed"], old_password):
        return message("Old Password Invalid")

    if not check_password_safety(new_password_1):
        return message(PASSWORD_RULES)

    if new_password_1 != new_password_2:
        return message("Passwords don't match")

    hashed_pass = generate_password_hash(new_password_1, method="pbkdf2:sha256")
    userQueries(db).update_password(user_id=user["user_id"], hashed_password=hashed_pass)

    return message("Update Successful", "green")
