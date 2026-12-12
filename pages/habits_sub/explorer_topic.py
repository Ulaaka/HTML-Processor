import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dash_table, dcc, html

from html_parser import category_mapping
from organiser import create_id_name
from queries.query_connection import query
from visual import (
    TABLE_STYLE,
    create_card,
    create_date_range,
    create_download_button,
    create_dropdown,
    table,
    create_details
)


PAGE_NAME = "explorer"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

ROWS_ID = f"{PAGE_NAME}_rows"
TIME_ID = f"{PAGE_NAME}_time"
CATEGORY_ID = f"{PAGE_NAME}_category"
TYPE_ID = f"{PAGE_NAME}_type"
SEARCH_ID = f"{PAGE_NAME}_search"
TABLE_ID = f"{PAGE_NAME}_table"

VIDEO_TYPES = ["All", "Video", "Reel", "Unavailable"]
TIMES_OF_DAY = ["All", "Morning", "Afternoon", "Evening", "Night"]


def explorer_layout():
    card_page = create_card(name="Explore Your Data")

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=query.first_day(),
        last_day=query.last_day(),
        as_row=False
    )

    rows_input = dbc.Col([
        html.H6("Rows to show:", className="content"),
        dcc.Input(id=ROWS_ID, value=20, type="number", min=1),
    ], md=4)

    time_dropdown = create_dropdown(
        id=TIME_ID,
        text="Time:",
        options=TIMES_OF_DAY,
        value="Morning",
        size=4
    )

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

    details = create_details(
        row_list=[
            dbc.Row([date_range, rows_input, time_dropdown]),
            dbc.Row([category_dropdown, type_dropdown])
        ]
    )

    return html.Div([
        card_page,
        html.Br(),
        details,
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
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(ROWS_ID, "value"),
    Input(TIME_ID, "value"),
    Input(CATEGORY_ID, "value"),
    Input(TYPE_ID, "value"),
    Input(SEARCH_ID, "value"),
)
def update_table(start_date, end_date, limit, time, video_category, video_type, search):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()
    time = None if time == "All" else time.lower()

    df = query.date_type_time_func(
        limit=limit,
        video_type=video_type,
        video_category=video_category,
        time=time,
        lower_range=start_date,
        upper_range=end_date
    )

    data, cols = table(
        table_df=df,
        url=["Video URL", "Channel URL"],
        accordion=False,
        search=search
    )

    return data, cols


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(ROWS_ID, "value"),
    State(TIME_ID, "value"),
    State(CATEGORY_ID, "value"),
    State(TYPE_ID, "value"),
    State(SEARCH_ID, "value"),
    prevent_initial_call=True
)
def download_explorer_csv(_, start_date, end_date, limit, time, video_category, video_type, search):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()
    time = None if time == "All" else time.lower()

    df = query.date_type_time_func(
        limit=limit,
        video_type=video_type,
        video_category=video_category,
        time=time,
        lower_range=start_date,
        upper_range=end_date
    )

    if search:
        df = df[
            df.astype(str)
            .apply(lambda c: c.str.contains(search, case=False, regex=False))
            .any(axis=1)
        ]

    return dcc.send_data_frame(
        df.to_csv,
        f"explorer_{start_date}_to_{end_date}.csv",
        index=False
    )