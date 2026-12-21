import dash
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash import html, dcc

app = dash.Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
)

server = app.server

brand = html.Span(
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
    brand=brand,
    color="primary",
    dark=True,
    sticky="top",
    className="app-navbar",
)

app.layout = dmc.MantineProvider(
    html.Div(
        [
            dcc.Location(id="urlLogin", refresh=True),
            navbar,
            dbc.Container(
                dash.page_container,
                fluid=True,
                className="app-container",
            ),
        ]
    )
)

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8050,
        debug=True,
        use_reloader=False,
    )
