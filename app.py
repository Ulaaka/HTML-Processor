import dash
import dash_bootstrap_components as dbc
from dash import html

app = dash.Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
)

band = html.Span(
    [
        html.Img(
            src="/assets/youtube_logo.png",
            height="40px",
            className="me-2 align-middle",
        ),
        html.Span("Watch History Analyser", className="align-middle"),
    ],
    className="d-inline-flex align-items-center",
)

navbar = dbc.NavbarSimple(
    [
        dbc.NavLink(page["name"], href=page["path"], active="exact")
        for page in dash.page_registry.values()
    ],
    brand=band,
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
    app.run(host="0.0.0.0", port=8050, debug=True, use_reloader=False)
    #app.run(debug=True, use_reloader=False)
