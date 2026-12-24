import dash, webbrowser, django, os

import dash_bootstrap_components as dbc
import dash_mantine_components as dmc

from dash import html, dcc, Input, Output
from flask import request, redirect, session
from decouple import config

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')
django.setup()

app = dash.Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True
)

server = app.server
server.secret_key = config("SECRET_KEY")

EXCLUSION = ["/login", "/register", "/upload", "/reset_code", "/reset_password"]

brand = html.Span(
    [
        html.Img(
            src="/assets/youtube_logo.png",
            height="40px",
            className="me-2 align-middle"
        ),
        html.Span("Watch History Analyser", className="align-middle")
    ],
    className="d-inline-flex align-items-center"
)


def is_profile(page):
    return page["relative_path"].startswith("/profile")


nav_pages = sorted(
    (page for page in dash.page_registry.values()
     if page["relative_path"] not in EXCLUSION),
    key=is_profile
)

navbar = dbc.NavbarSimple(
    [
        dbc.NavLink(
            page["name"],
            href=page["relative_path"],
            active="exact",
            **({"id": "profile_link", "className": "ms-lg-4"} if is_profile(page) else {})
        )
        for page in nav_pages
    ],
    brand=brand,
    color="primary",
    dark=True,
    sticky="top",
    fluid=True,
    className="app-navbar"
)

app.layout = dmc.MantineProvider(
    html.Div(
        [
            dcc.Location(id="url", refresh="callback-nav"),
            html.Div(navbar, id="navbar", style={"display": "none"}),
            dbc.Container(
                dash.page_container,
                fluid=True,
                className="app-container",
                id="page-container"
            )
        ]
    )
)

@server.before_request
def show_login_first():
    if request.path == "/" and not session.get("logged_in"):
        return redirect("/login")

@app.callback(
    Output("navbar", "style"),
    Output("page-container", "className"),
    Output("profile_link", "active"),
    Input("url", "pathname")
)
def toggle_dashboard_layout(pathname):
    profile_active = pathname.startswith("/profile")

    if pathname in EXCLUSION:
        return {"display": "none"}, "", profile_active
    return {}, "app-container", profile_active

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=True, use_reloader=False)