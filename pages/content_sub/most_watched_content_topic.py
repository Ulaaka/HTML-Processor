import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
from main.html_parser import category_mapping
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache
from visual import (
    create_accordion,
    create_card,
    create_date_range,
    create_button,
    create_dropdown,
    create_slider,
    create_filter_details,
    create_horizontal_bar_graph,
    create_table
)


PAGE_NAME = "most_watched_content"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SLIDER_ID = f"{PAGE_NAME}_slider"
CATEGORY_ID = f"{PAGE_NAME}_category"
TYPE_ID = f"{PAGE_NAME}_type"
GRAPH_ID = f"{PAGE_NAME}_graph"

VIDEO_TYPES = ["All", "Video", "Reel", "Unavailable"]


def most_watched_content_layout():
    card_page = create_card("Most Watched Content During Selected Period")

    slider = create_slider(id=SLIDER_ID, min_value=5, max_value=40, value=20, increment=5)

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_ID,
        text="Category",
        options=["All"] + list(category_mapping.values()),
        value="All",
        size=4
    )

    type_dropdown = create_dropdown(
        id=TYPE_ID,
        text="Video Type",
        options=VIDEO_TYPES,
        value="All",
        size=4
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)

    details = create_filter_details(
        row_list=[
            slider,
            dbc.Row([date_range, category_dropdown, type_dropdown])
        ]
    )

    return html.Div([
        card_page,
        html.Br(),
        details,
        html.Br(),
        dcc.Graph(id=GRAPH_ID),
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])

@user_cache
def most_watched_videos_result(value, start_date, end_date, video_category, video_type):
    return get_query().the_most_watched_videos(
        limit=value,
        video_type=video_type,
        video_category=video_category,
        lower_range=start_date,
        upper_range=end_date
    )

@user_cache
def build_most_watched_videos(value, start_date, end_date, video_category, video_type):
    df = most_watched_videos_result(value, start_date, end_date, video_category, video_type)

    figure = create_horizontal_bar_graph(df, x="Total Watch", y="Name")
    accordion = \
    [
        dbc.AccordionItem(
            create_table(df, url="URL"),
            title="Show data"
        )
    ]
    return figure, accordion

@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(CATEGORY_ID, "value"),
    Input(TYPE_ID, "value")
)
def update_table(value, start_date, end_date, video_category, video_type):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    return build_most_watched_videos(value, start_date, end_date, video_category, video_type)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(CATEGORY_ID, "value"),
    State(TYPE_ID, "value"),
    prevent_initial_call=True
)
def download_most_watched_content_csv(_, value, start_date, end_date, video_category, video_type):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = most_watched_videos_result( value, start_date, end_date, video_category, video_type)

    return dcc.send_data_frame(
        df.to_csv,
        f"most_watched_content_{start_date}_to_{end_date}.csv",
        index=False
    )
