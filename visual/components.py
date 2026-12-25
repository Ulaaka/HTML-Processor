import pandas as pd
import dash_mantine_components as dmc
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html, no_update
from .theme import TABLE_STYLE, TIMELINE_CENTRE


def create_block(value, label, size=4):
    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H4(value, className="mb-0 text-truncate"),
                html.Small(label, className="text-muted"),
            ]),
            className="h-100"
        ),
        md=size
    )


def create_accordion(id):
    return dbc.Accordion(id=id, start_collapsed=True, flush=True)


def create_scroll_area(id, height=500):
    return dmc.ScrollArea(html.Div(id=id), h=height, type="auto")


def create_card(name):
    return dbc.Card(name, body=True, className="mt-2")


def create_row_3(id):
    return dbc.Row(id=id, className="mb-3 g-3")


def create_timeline_videos(df, main, main_url, badge, timestamp, side, side_url):
    centre_line = html.Div(style=TIMELINE_CENTRE)
    dict = df.to_dict("records")

    items = []
    for i, r in enumerate(dict):
        result = create_timeline_format(i)

        dot = html.Div(style=result['dot'])
        content = html.Div([
            html.Div([html.A(r[main], href=r[main_url], target="_blank", rel="noreferrer"), " ", dbc.Badge(r[badge], color="secondary")]),
            html.Div(f"{r[timestamp]:{"%H:%M:%S"}}"),
            html.Div(html.A(r[side], href=r[side_url], target="_blank", rel="noreferrer")),
        ])
        items.append(html.Div([dot, content], style=result['items']))

    return html.Div([centre_line, *items], style=result['position'])


def create_timeline_channel(df, channel_name, channel_url, badge, total_watch, year_month):
    centre_line = html.Div(style=TIMELINE_CENTRE)
    dict = df.to_dict("records")

    items = []
    for i, r in enumerate(dict):
        result = create_timeline_format(i)

        dot = html.Div(style=result['dot'])
        content = html.Div([
            html.Div([html.A(r[channel_name], href=r[channel_url], target="_blank", rel="noreferrer"),
                      " ", dbc.Badge(r[badge], color="secondary")]),
            html.Div(f"Total Watch: {r[total_watch]}"),
            html.Div(html.Strong(r[year_month])),
        ])
        items.append(html.Div([dot, content], style=result['items']))

    return html.Div([centre_line, *items], style=result['position'])


def create_table(table_df, url=None, accordion=True, search=None):
    table_df = table_df.copy()

    if url is None:
        url = []

    if not isinstance(url, (list, tuple, set)):
        url = [url]

    if search:
        table_df = filter_data(table_df, search)

    for c in table_df.columns:
        if pd.api.types.is_datetime64_any_dtype(table_df[c]):
            table_df[c] = table_df[c].dt.strftime("%Y-%m-%d %H:%M")

    for i in url:
        table_df[i] = table_df[i].map(lambda u: f"[open]({u})")

    cols = [{"name": str(c), "id": str(c), **({"presentation": "markdown"} if c in url else {})} for c in table_df.columns]

    if accordion:
        return dash_table.DataTable(data=table_df.to_dict("records"), columns=cols, **TABLE_STYLE)
    else:
        return table_df.to_dict("records"), cols


def create_stats_card(role, entry, unit="Videos", dim_card=False, size=4):
    value, labels = entry

    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H4(
                    [value, html.Small(f" {unit}", className="text-muted")],
                    className="mb-0 text-truncate"
                ),
                html.Small(f"{role.upper()} Video Difference", className="text-muted"),

                html.Div(
                    [dbc.Badge(lbl, color="secondary", className="me-1") for lbl in labels],
                    className="mt-2"
                )
            ]),
            className="opacity-50" if dim_card else ""
        ),
        md=size
    )

def create_graph_card(title, graph_id, width, col_id=None, title_id=None):
    """
    Card for holding a graph
    """
    title_props = {"id": title_id} if title_id else {}
    col_props = {"id": col_id} if col_id else {}
    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H6(title, className="graph-title", **title_props),
                dcc.Graph(id=graph_id, config={"displayModeBar": False}),
            ]),
            className="graph-card h-100",
        ),
        xs=12,
        lg=width,
        **col_props
    )

def create_details_row(label, value, component_id):
    return dmc.Group(
        [
            dmc.Text(label, fw=600, w=90),
            dmc.Text(value, id=component_id, c="green")
        ],
        gap="sm", mb=15, wrap="nowrap", style={"wordBreak": "break-word"}
    )


def create_time_interval(id, leap = 1000):
    return  dcc.Interval(
            id=id,
            interval=leap,
            n_intervals=0,
            disabled=True
    )


def create_text_link(text, link_label, redirect):
    return dmc.Text(
        [text,
            dcc.Link(link_label, href=redirect)],
        c="dimmed", size="sm", ta="center", mt=12
    )


def create_paper(content, maw):
    return dmc.Paper(
            shadow="lg",
            p=45,
            radius="lg",
            w="100%",
            maw=maw,
            children=content
        )


def create_load_screen(id):
    return     dcc.Loading(
        type="circle",
        color="#0866ff",
        fullscreen=True,
        children=dmc.Text(
            id=id,
            size="sm",
            ta="center",
            mt=15
        )
    )


def create_countdown(time):
    remaining = max(60 - time, 0)

    if remaining == 0:
        return False, "You can now request code now"

    return True, f"Remaining time: {remaining} seconds"


def create_error_text(message, outputs=3):
    text = dmc.Text(message, c="red", size="sm", ta="center", mt=12)
    if outputs == 1:
        return text
    return (text,) + (no_update,) * (outputs - 1)


def create_timeline_format(iteration):
    on_left = iteration % 2 == 0
    edge = "right" if on_left else "left"

    return {
        'dot': {
            "position": "absolute", "top": "4px", edge: "-7px", "zIndex": 1,
            "width": "14px", "height": "14px", "borderRadius": "50%",
            "background": "#0d6efd", "border": "2px solid white"
        },
        'items': {
            "position": "relative", "width": "50%",
            "marginLeft": "0" if on_left else "50%",
            "padding": "0 28px 24px 0" if on_left else "0 0 24px 28px",
            "textAlign": edge
        },
        'position': {"position": "relative"}
    }


def filter_data(table_df, search):
    return table_df[table_df.astype(str).apply(lambda c: c.str.contains(search, case=False, regex=False)).any(axis=1)]
