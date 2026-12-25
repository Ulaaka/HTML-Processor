import dash, django, os

import dash_bootstrap_components as dbc
import dash_mantine_components as dmc

from dash import html, dcc, Input, Output
from flask import request, redirect, session
from decouple import config
from dash_social_signin import install_assets
from authentication.social_back import social_auth

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')
django.setup()
install_assets("./assets") 
app = dash.Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap",
    ],
    suppress_callback_exceptions=True
)

server = app.server
server.secret_key = config("SECRET_KEY")
app.server.secret_key = config("GOOGLE_CLIENT_SECRET")
app.server.register_blueprint(social_auth)


EXCLUSION = ["/login", "/register", "/upload", "/reset_code", "/reset_password"]
RETURNABLE = ["/upload", "/reset_code", "/reset_password"]

brand = dcc.Link(
    [html.Img(src="/assets/youtube_logo.png", height="28px"),
     html.Span("Watch History Analyser")],
    href="/",
    className="side-brand"
)


def is_profile(page):
    return page["relative_path"].startswith("/profile")


nav_pages = sorted(
    (page for page in dash.page_registry.values()
     if page["relative_path"] not in EXCLUSION),
    key=is_profile
)

PROFILE_LINKS = [("Email", "/profile/email"), ("Password", "/profile/password"),
                 ("Delete account", "/profile/delete")]


def nav_item(page):
    if not is_profile(page):
        return dbc.NavLink(page["name"], href=page["relative_path"], active="exact")

    sub_links = [dbc.NavLink(label, href=href, active="exact") for label, href in PROFILE_LINKS]
    sub_links.append(
        dbc.NavLink("Log out", href="/logout", external_link=True, className="text-danger")
    )

    return html.Div(
        [
            dbc.NavLink(page["name"], href=page["relative_path"], id="profile_link"),
            html.Div(sub_links, className="side-sub"),
        ],
        className="side-profile"
    )

sidebar = html.Aside(
    [
        brand,
        dbc.Nav([nav_item(page) for page in nav_pages],
                vertical=True, pills=True, className="side-nav"),
    ],
    className="sidebar"
)

app.layout = dmc.MantineProvider(
    html.Div(
        [
            dcc.Location(id="url", refresh="callback-nav"),
            html.Button(id="theme-toggle", className="theme-toggle"),
            dcc.Link("← Dashboard", href="/", id="back-link", className="back-link",
                     style={"display": "none"}),
            html.Div([html.Button("☰", id="sidebar-toggle", className="sidebar-toggle",
                                  title="Show or hide the menu"), sidebar],
                     id="navbar", style={"display": "none"}),
            dbc.Container(
                dash.page_container,
                fluid=True,
                className="app-container",
                id="page-container"
            )
        ]
    ),
    id="mantine"
)


@server.before_request
def show_login_first():
    if request.path == "/" and not session.get("logged_in"):
        return redirect("/login")


@app.callback(
    Output("navbar", "style"),
    Output("page-container", "className"),
    Output("profile_link", "active"),
    Output("back-link", "style"),
    Input("url", "pathname")
)
def toggle_dashboard_layout(pathname):
    profile_active = pathname.startswith("/profile")

    show_back = pathname in RETURNABLE and session.get("logged_in")
    back_style = {} if show_back else {"display": "none"}

    if pathname in EXCLUSION:
        return {"display": "none"}, "", profile_active, back_style
    return {}, "app-container", profile_active, back_style


@app.server.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

app.clientside_callback(
    """
    function(clicks) {
        let theme = localStorage.getItem("theme") || "dark";
        if (clicks) theme = theme === "dark" ? "light" : "dark";
        localStorage.setItem("theme", theme);
        document.documentElement.setAttribute("data-theme", theme);
        document.documentElement.setAttribute("data-bs-theme", theme);
        return [theme === "dark" ? "Light theme" : "Dark theme", theme];
    }
    """,
    Output("theme-toggle", "children"),
    Output("mantine", "forceColorScheme"),
    Input("theme-toggle", "n_clicks")
)

app.clientside_callback(
    """
    function(clicks) {
        let state = localStorage.getItem("sidebar") || "open";
        if (clicks) state = state === "open" ? "closed" : "open";
        localStorage.setItem("sidebar", state);
        document.documentElement.setAttribute("data-sidebar", state);
        // animate only after first load, then let charts refit the new width
        setTimeout(() => document.documentElement.setAttribute("data-ready", ""), 50);
        setTimeout(() => window.dispatchEvent(new Event("resize")), 300);
        return state === "open";
    }
    """,
    Output("sidebar-toggle", "aria-expanded"),
    Input("sidebar-toggle", "n_clicks")
)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=True, use_reloader=False)
