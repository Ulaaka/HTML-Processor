import dash
from dash import html, dcc, callback, Input, Output, State
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from flask import session

dash.register_page(__name__, path="/upload", name="Upload")

content = [
    dmc.Text("Upload your history", size="30px", fw=800, ta="center", mb=5),
    html.Br(),
    dcc.Upload(
        id="history_upload",
        accept=".html",
        multiple=True,
        children=dmc.Stack(
            align="center",
            gap=8,
            children=[
                DashIconify(icon="mdi:cloud-upload-outline", width=52),
                dmc.Text("Drop your file here", fw=600)
            ]
        ),
        className = "drag-drop"
    ),
    dmc.Text(id="upload_status", size="sm", ta="center", mt=15)
]

layout = dmc.Center(
    [
        dmc.Paper(
            shadow="lg",
            p=45,
            radius="lg",
            w="100%",
            maw=520,
            className="auth-card",
            children=content
        ),
        dmc.Button(
            "Skip",
            id="skip_button",
            n_clicks=0,
            variant="subtle",
            style={"position": "fixed", "left": 24, "top": 24}
        )
    ],
    mih="100vh",
    p="md",
    className="auth-page"
)

@callback(
    Output("upload_status", "children"),
    Input("history_upload", "contents"),
    State("history_upload", "filename"),
    prevent_initial_call=True
)
def show_file(contents, filename):
    if not contents:
        return dash.no_update
    if not filename.lower().endswith(".html"):
        return "Please choose an .html file."
    return f"Selected: {filename}"


@callback(
    Output("url", "pathname", allow_duplicate=True),
    Input("skip_button", "n_clicks"),
    prevent_initial_call=True,
)
def go_to_dashboard(n_clicks):
    if not n_clicks:
        return dash.no_update
    session["has_uploaded"] = True
    return "/"