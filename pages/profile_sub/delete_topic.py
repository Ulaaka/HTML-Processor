import dash_mantine_components as dmc

from dash import html, callback, Input, Output, State, no_update
from flask import session
from werkzeug.security import check_password_hash

from queries.db_queries_duckdb import userQueries
from queries.query_connection import db
from main.visual import password_input
from .profile_user import get_current_user


def delete_layout():
    return html.Div([
        dmc.Text("Delete profile", size="xl", fw=700, mb=8),
        dmc.Text("This permanently deletes your account and watch history.",
                 c="dimmed", mb=20),
        password_input("delete_password", "Current Password",
                       "Enter your current password"),
        dmc.Checkbox(id="delete_confirm", label="I understand this cannot be undone",
                     checked=False, mb=20),
        html.Button("Delete my profile", id="delete_button", n_clicks=0,
                    type="button", className="delete-button"),
        dmc.Text(id="delete_message", c="red", size="sm", ta="center", mt=12)
    ])


@callback(
    Output("url", "pathname", allow_duplicate=True),
    Output("delete_message", "children"),
    Input("delete_button", "n_clicks"),
    State("delete_password", "value"),
    State("delete_confirm", "checked"),
    prevent_initial_call=True
)
def delete_profile(n_clicks, password, confirmed):
    if not n_clicks:
        return no_update, no_update

    user = get_current_user()

    if not user:
        return no_update, "Log in to delete your profile"

    if not password or not check_password_hash(user["password_hashed"], password):
        return no_update, "Password Invalid"

    if not confirmed:
        return no_update, "Tick the box to confirm"

    try:
        userQueries(db).delete_user(user["user_id"])
    except Exception as e:
        return no_update, f"Delete Unsuccessful: {e}"

    session.clear()

    return "/login", ""
