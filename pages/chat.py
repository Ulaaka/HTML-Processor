import json
import uuid

import dash
import dash_bootstrap_components as dbc
import pandas as pd
from dash import html, dcc, callback, Input, Output, State, no_update
from flask import session

from ai_chat.agent import answer
from ai_chat.analysis_tool import make_analysis_tool
from ai_chat.sql_tools import make_sql_tool
from ai_chat.tools import make_tools
from utils.helpers import get_query

dash.register_page(__name__, path="/chat", name="Ask AI")

MAX_TURNS = 10

layout = dbc.Container([
    html.Div([
        html.H2("Ask about your history", className="mb-0"),
        dbc.Button("New chat", id="chat-clear", color="secondary", outline=True, size="sm"),
    ], className="d-flex justify-content-between align-items-center my-3"),
    dcc.Store(id="chat-history", storage_type="session", data={}),
    html.Div(id="chat-log"),
    html.Div([dbc.Spinner(size="sm"), " Looking through your history..."],
             id="chat-status", style={"display": "none"}),
    dbc.InputGroup([
        dbc.Input(id="chat-question", placeholder="Which channels did I watch most in 2025?",
                  maxLength=500),
        dbc.Button("Send", id="chat-send"),
    ], className="mt-3 mb-4"),
], style={"maxWidth": "900px"})


def chat_owner():
    """Stops one login from seeing another's chats in the same browser tab."""
    return session.setdefault("chat_id", uuid.uuid4().hex)


def saved_turns(data):
    if not session.get("logged_in") or not data or data.get("owner") != chat_owner():
        return []
    return data["turns"]


def pack(kind, title, content):
    """Turn a table or figure into JSON so it can be stored."""
    if kind == "graph":
        content.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#888", margin=dict(l=20, r=20, t=50, b=20))
        return {"kind": kind, "title": title, "content": json.loads(content.to_json())}
    table = content.head(50).rename(columns=lambda c: str(c).replace("_", " ").capitalize())
    rows = json.loads(table.to_json(orient="records", date_format="iso"))
    return {"kind": kind, "title": title, "content": rows}


def show(item):
    if item["kind"] == "graph":
        return dcc.Graph(figure=item["content"], config={"displayModeBar": False})
    return html.Div([
        html.H6(item["title"], className="mt-3"),
        dbc.Table.from_dataframe(pd.DataFrame(item["content"]), striped=True, hover=True,
                                 responsive=True, size="sm"),
    ])


@callback(Output("chat-log", "children"), Input("chat-history", "data"))
def render(data):
    turns = saved_turns(data)
    if not turns:
        return html.P("Ask a question to get started.", className="text-muted")
    items = [
        dbc.AccordionItem(
            [dcc.Markdown(turn["reply"])] + [show(item) for item in turn["shown"]],
            title=turn["question"], item_id=str(i))
        for i, turn in enumerate(turns)
    ]
    return dbc.Accordion(items, active_item=str(len(turns) - 1))


@callback(
    Output("chat-history", "data"),
    Output("chat-question", "value"),
    Input("chat-send", "n_clicks"),
    Input("chat-question", "n_submit"),
    State("chat-question", "value"),
    State("chat-history", "data"),
    running=[(Output("chat-send", "disabled"), True, False),
             (Output("chat-clear", "disabled"), True, False),
             (Output("chat-status", "style"), {}, {"display": "none"})],
    prevent_initial_call=True,
)
def send(_clicks, _submit, question, data):
    if not (question or "").strip():
        return no_update, no_update
    if not session.get("logged_in"):
        turn = {"question": question, "reply": "Please log in first.", "shown": []}
        return {"owner": chat_owner(), "turns": [turn]}, ""

    turns = saved_turns(data)
    past = []
    for turn in turns[-3:]:
        past += [{"role": "user", "content": turn["question"]},
                 {"role": "assistant", "content": turn["reply"]}]

    shown = []
    try:
        query = get_query()
        sql_tool = make_sql_tool(query, shown)
        analysis_tool = make_analysis_tool(query, shown)

        tools = [
            sql_tool,
            analysis_tool,
            *make_tools(query)
        ]
        reply = answer(question, past, tools)
        packed = [pack(*item) for item in shown]
    except Exception:
        dash.get_app().logger.exception("chat failed")
        reply, packed = "Something went wrong. Check the terminal for the error.", []

    turns = turns + [{"question": question, "reply": reply, "shown": packed}]
    return {"owner": chat_owner(), "turns": turns[-MAX_TURNS:]}, ""


@callback(
    Output("chat-history", "data", allow_duplicate=True),
    Input("chat-clear", "n_clicks"),
    prevent_initial_call=True,
)
def clear(_clicks):
    return {}