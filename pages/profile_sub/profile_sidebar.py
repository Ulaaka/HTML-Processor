import dash_bootstrap_components as dbc
import dash_mantine_components as dmc

from dash import html, callback, Input, Output, no_update
from flask import session

from .profile_user import get_current_user


def sidebar_profile(active_path):
    user = get_current_user()

    links = [
        ("Change email", "/profile/email"),
        ("Change password", "/profile/password"),
        ("Delete profile", "/profile/delete"),
    ]

    info_card = dbc.Card(dbc.CardBody([
        dmc.Text(user["username"] if user else "Not found", id="username", fw=800),
        dmc.Text(user["email"] if user else "Not found", id="email",
                 c="dimmed", size="sm", style={"wordBreak": "break-word"})
    ]))

    nav_card = dbc.Card(
        dbc.CardBody([
            dbc.Nav(
                [
                    dbc.NavLink(name, href=href, active=href == active_path)
                    for name, href in links
                ],
                vertical=True,
                pills=True,
            ),
            html.Hr(),
            dmc.Button(
                "Log out",
                id="logout_button",
                n_clicks=0,
                className = "delete-button"
            ),
        ]),
        className="sidebar",
    )

    return html.Div([info_card, nav_card])


@callback(
    Output("url", "pathname", allow_duplicate=True),
    Input("logout_button", "n_clicks"),
    prevent_initial_call=True
)
def logout(n_clicks):
    if not n_clicks:
        return no_update

    session.clear()

    return "/login"