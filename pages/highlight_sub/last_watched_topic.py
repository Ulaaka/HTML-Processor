import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dash_table, dcc, html

from html_parser import category_mapping
from organiser import create_id_name
from queries.query_connection import query
from visual import (
    TABLE_STYLE,
    create_card,
    create_download_button,
    create_dropdown,
    create_filter_panel,
    table
)


PAGE_NAME = "last_watched"
name_dict = create_id_name(page_name=PAGE_NAME)

DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

ROWS_ID = f"{PAGE_NAME}_rows"
CATEGORY_ID = f"{PAGE_NAME}_category"
TYPE_ID = f"{PAGE_NAME}_type"
SEARCH_ID = f"{PAGE_NAME}_search"
TABLE_ID = f"{PAGE_NAME}_table"

VIDEO_TYPES = ["All", "Video", "Reel", "Unavailable"]


def last_watched_layout():
    card_page = create_card(name="Shows Last Watched Content Based On Filters")

    rows_input = dbc.Col([
        html.H6("Results to show:", className="content"),
        dcc.Input(id=ROWS_ID, value=20, type="number", min=1),
    ], md=4)

    category_dropdown = create_dropdown(
        id=CATEGORY_ID,
        text="Category:",
        options=["All"] + list(category_mapping.values()),
        value="All",
        size=4
    )

    type_dropdown = create_dropdown(
        id=TYPE_ID,
        text="Video Type:",
        options=VIDEO_TYPES,
        value="All",
        size=4
    )

    download_button = create_download_button(id=DOWNLOAD_BUTTON_ID)
    filter_panel = create_filter_panel(row_list=[dbc.Row([rows_input, category_dropdown, type_dropdown])])

    return html.Div([
        card_page,
        html.Br(),
        filter_panel,
        html.Br(),
        dcc.Input(id=SEARCH_ID, type="text", placeholder="Search"),
        html.Br(),
        html.Br(),
        download_button,
        dash_table.DataTable(id=TABLE_ID, **TABLE_STYLE),
        dcc.Download(id=DOWNLOAD_ID)
    ])


@callback(
    Output(TABLE_ID, "data"),
    Output(TABLE_ID, "columns"),
    Input(ROWS_ID, "value"),
    Input(SEARCH_ID, "value"),
    Input(CATEGORY_ID, "value"),
    Input(TYPE_ID, "value")
)
def update_table(rows, search, video_category, video_type):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = query.first_last_videos_ever_watched(
        rows,
        video_category=video_category,
        video_type=video_type,
        first_or_last=False
    )

    data, cols = table(table_df=df, url="URL", accordion=False, search=search)

    return data, cols


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(ROWS_ID, "value"),
    State(SEARCH_ID, "value"),
    State(CATEGORY_ID, "value"),
    State(TYPE_ID, "value"),
    prevent_initial_call=True
)
def download_last_watched_csv(_, rows, search, video_category, video_type):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = query.first_last_videos_ever_watched(
        rows,
        video_category=video_category,
        video_type=video_type,
        first_or_last=False
    )

    if search:
        df = df[
            df.astype(str)
            .apply(lambda c: c.str.contains(search, case=False, regex=False))
            .any(axis=1)
        ]

    return dcc.send_data_frame(df.to_csv, "last_watched.csv", index=False)
