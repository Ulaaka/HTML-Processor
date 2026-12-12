import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html

from html_parser import category_mapping
from organiser import create_id_name
from queries.query_connection import query
from visual import (
    create_accordion,
    create_card,
    create_date_range,
    create_download_button,
    create_dropdown,
    create_slider,
    create_details,
    hbar,
    table
)


PAGE_NAME = "longest_titles"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SLIDER_ID = f"{PAGE_NAME}_slider"
CATEGORY_ID = f"{PAGE_NAME}_category"
TYPE_ID = f"{PAGE_NAME}_type"
GRAPH_ID = f"{PAGE_NAME}_graph"
SEARCH_ID = f"{PAGE_NAME}_search"

VIDEO_TYPES = ["All", "Video", "Reel", "Unavailable"]


def longest_titles_layout():
    card_page = create_card(name="Shows Longest Titles Based On Filters")

    slider = create_slider(id=SLIDER_ID, min_value=5, max_value=40, value=20, increment=5)

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=query.first_day(),
        last_day=query.last_day(),
        as_row=False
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
    accordion = create_accordion(id=ACCORDION_ID)

    details = create_details(
        row_list=
        [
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
        dcc.Input(id=SEARCH_ID, type="text", placeholder="Search"),
        html.Br(),
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(CATEGORY_ID, "value"),
    Input(TYPE_ID, "value"),
    Input(SEARCH_ID, "value")
)
def update_table(rows, start_date, end_date, video_category, video_type, search):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = query.the_longest_titled_video(
        video_limit=rows,
        video_category=video_category,
        video_type=video_type,
        lower_range=start_date,
        upper_range=end_date
    )

    figure = hbar(df, x="Title Length", y="Name").update_layout(height=420)

    return figure, [
        dbc.AccordionItem(
            table(table_df=df, url="URL", search=search),
            title="Show Table"
        )
    ]


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(CATEGORY_ID, "value"),
    State(TYPE_ID, "value"),
    State(SEARCH_ID, "value"),
    prevent_initial_call=True
)

def download_longest_csv(_, rows, start_date, end_date, video_category, video_type, search):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = query.the_longest_titled_video(
        video_limit=rows,
        video_category=video_category,
        video_type=video_type,
        lower_range=start_date,
        upper_range=end_date,
    )

    if search:
        df = df[
            df.astype(str)
            .apply(lambda c: c.str.contains(search, case=False, regex=False))
            .any(axis=1)
        ]

    return dcc.send_data_frame(
        df.to_csv,
        f"longest_titles_{start_date}_to_{end_date}.csv",
        index=False
    )
