import dash, os, base64
from dash import html, dcc, callback, Input, Output, State, no_update
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from flask import session
from pathlib import Path
from main.html_parser import HTML_Parser
from main.html_processor import HTML_Processor
from io import StringIO
from queries.query_connection import db
from queries.db_queries_duckdb import QueryProcessorDuck

dash.register_page(__name__, path="/upload", name="Upload")
DATA_FOLDER = 'watch_history_storage'
content = [
    dmc.Text("Upload your history", size="30px", fw=800, ta="center", mb=5),
    html.Br(),
    dcc.Upload(
        id="history_upload",
        accept=".html",
        multiple=False,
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
    dcc.Loading(
        type="circle",
        color="#0866ff",
        fullscreen=True,
        children=dmc.Text(
            id="upload_status",
            size="sm",
            ta="center",
            mt=15
        )
    )]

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
    Output("url", "pathname", allow_duplicate=True),
    Output("upload_status", "children"),
    Input("history_upload", "contents"),
    State("history_upload", "filename"),
    prevent_initial_call=True
)
def save_file(contents, filename):

    if not contents or not filename:
        return no_update, no_update

    if not filename.upper().endswith(".HTML"):
        return no_update, "File format should be html"

    result = contents.split(",", 1)
    html_text = base64.b64decode(result[-1])\
                .decode("utf-8", errors="replace")

    user = session.get("user_info")

    parser = HTML_Parser(StringIO(html_text), user[-1])
    HTML_Processor(parser.history_list, db)

    session["has_uploaded"] = True

    return "/", "File has been processed"

@callback(
    Output("url", "pathname", allow_duplicate=True),
    Input("skip_button", "n_clicks"),
    prevent_initial_call=True,
)
def go_to_dashboard(n_clicks):
    if not n_clicks:
        return no_update

    session["has_uploaded"] = True
    return "/"