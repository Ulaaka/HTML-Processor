import dash_bootstrap_components as dbc

from dash import html, dcc, callback, Output, Input, State

from main.html_parser import category_mapping
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_table,
    create_clock_graph,
    create_date_range,
    create_dropdown,
    create_button,
    create_accordion,
    create_card,
    create_filter_panel
)


PAGE_NAME = "time_day"
name_dict = create_id_name(PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
CATEGORY_DROPDOWN_ID = f"{PAGE_NAME}_category"
TYPE_DROPDOWN_ID = f"{PAGE_NAME}_type"
GRAPH_ID = name_dict["graph"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]


def time_day_layout():

    card = create_card("Watch Activity For Each Hour Given Selected Duration")

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_DROPDOWN_ID,
        text="Category",
        options=["All"] + list(category_mapping.values()),
        value="All"
    )

    type_dropdown = create_dropdown(
        id=TYPE_DROPDOWN_ID,
        text="Video Type",
        options=["All", "Video", "Reel", "Unavailable"],
        value="All"
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(row_list=[
        dbc.Row([
            date_range,
            category_dropdown,
            type_dropdown
        ])
    ])

    return html.Div([
        card,
        html.Br(),
        filter_panel,
        html.Br(),
        dcc.Graph(id=GRAPH_ID),
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])


@user_cache
def time_day_result(start_date, end_date, video_type, video_category):
    return get_query().time_of_the_day(
        lower_range=start_date,
        upper_range=end_date,
        video_type=video_type,
        video_category=video_category
    )


@user_cache
def build_time_day(video_category, video_type, start_date, end_date):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = time_day_result(start_date, end_date, video_type, video_category)
    df = df.copy()

    return create_clock_graph(df), [
        dbc.AccordionItem(create_table(table_df=df), title="Show Table")
    ]


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(CATEGORY_DROPDOWN_ID, "value"),
    Input(TYPE_DROPDOWN_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date")
)
def update_graph(video_category, video_type, start_date, end_date):

    return build_time_day(video_category, video_type, start_date, end_date)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(CATEGORY_DROPDOWN_ID, "value"),
    State(TYPE_DROPDOWN_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    prevent_initial_call=True
)
def download_time_day_csv(_, video_category, video_type, start_date, end_date):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = time_day_result(start_date, end_date, video_type, video_category)

    return dcc.send_data_frame(
        df.to_csv,
        f"time_of_day_{start_date}_to_{end_date}.csv",
        index=False
    )
