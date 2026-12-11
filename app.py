import dash
import dash_bootstrap_components as dbc
from dash import html

app = dash.Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
)

navbar = dbc.NavbarSimple(
    [
        dbc.NavLink(page["name"], href=page["path"], active="exact")
        for page in dash.page_registry.values()
    ],
    brand="Youtube Watch History Analyser",
    color="primary",
    dark=True,
    sticky="top",
    className="app-navbar",
)

app.layout = html.Div(
    [
        navbar,
        dbc.Container(dash.page_container, fluid=True, className="app-container"),
    ]
)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
