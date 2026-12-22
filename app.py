import dash
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash import html, dcc, Input, Output
from flask import request, redirect, session
from decouple import config
import webbrowser, django, os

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

navbar = dbc.NavbarSimple(
    [
        dbc.NavLink(page["name"], href=page["relative_path"], active="exact")
        for page in dash.page_registry.values()
        if page["relative_path"] not in EXCLUSION
    ],
    brand=brand,
    color="primary",
    dark=True,
    sticky="top",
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
    Input("url", "pathname")
)
def toggle_dashboard_layout(pathname):
    if pathname in EXCLUSION:
        return {"display": "none"}, ""
    return {}, "app-container"

if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:8050/login")
    app.run(host="0.0.0.0", port=8050, debug=True, use_reloader=False)
