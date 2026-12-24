import dash, base64
import dash_mantine_components as dmc

from dash import html,  callback, Input, Output, State, no_update
from flask import session
from io import StringIO

from main.html_parser import HTML_Parser
from main.html_processor import HTML_Processor
from queries.query_connection import db
from main.visual import (
    create_load_screen,
    create_upload_button,
    create_paper
)

dash.register_page(__name__, path="/upload", name="Upload")

content = [
    dmc.Text("Upload your history", size="30px", fw=800, ta="center", mb=5),
    html.Br(),
    create_upload_button("history_upload", ".html", "Drop your file here"),
    create_load_screen("upload_status")
]

layout = dmc.Center(
    [
        create_paper(content, 520),
        dmc.Button(
            "Skip",
            id="skip_button",
            n_clicks=0,
            variant="subtle",
            style={"position": "fixed", "left": 24, "top": 24}
        )
    ],
    mih="100vh",
    p="md"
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
    HTML_Processor(parser.history_list, db, user[-1])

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