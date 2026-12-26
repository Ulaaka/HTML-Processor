
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Output, Input, State
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache
from visual import (
    create_table,
    scatter_graph,
    create_card,
    create_date_range,
    create_slider,
    create_dropdown,
    create_button,
    create_accordion,
    create_filter_details
)
from main.html_parser import category_mapping


PAGE_NAME = "favorite_words"
name_dict = create_id_name(page_name=PAGE_NAME)

GRAPH_ID = name_dict["graph"]
SLIDER_ID = name_dict["slider"]
DATE_RANGE_ID = name_dict["date_range"]
CATEGORY_DROPDOWN_ID = name_dict["dropdown"] + "_category"
TYPE_DROPDOWN_ID = name_dict["dropdown"] + "_type"
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]


def favorite_words_layout():
    card = create_card(name="Favorite Words During Selected Period")

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False
    )

    slider = create_slider(
        id=SLIDER_ID,
        min_value=5,
        max_value=40,
        value=20,
        increment=5
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_DROPDOWN_ID,
        text="Category",
        options=["All"] + list(category_mapping.values()),
        value="All",
        size=4
    )

    type_dropdown = create_dropdown(
        id=TYPE_DROPDOWN_ID,
        text="Video Type",
        options=["All", "Video", "Reel", "Unavailable"],
        value="All",
        size=4
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)

    details = create_filter_details(
        row_list=
        [
            slider,
            dbc.Row([date_range, category_dropdown, type_dropdown])
        ]
    )

    return html.Div([
        card,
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
def most_repeated_result(value, start_date, end_date, video_category, video_type):
    return get_query().the_most_repeated_words(
        limit=value,
        video_type=video_type,
        video_category=video_category,
        lower_range=start_date,
        upper_range=end_date
    )

@user_cache
def build_most_repeated(value, start_date, end_date, video_category, video_type):
    df = most_repeated_result(value, start_date, end_date, video_category, video_type)

    figure = scatter_graph(
        graph_df=df,
        x_axis="Total Count",
        y_axis="Word",
        size_value="Total Count"
    )

    accordion = \
    [
        dbc.AccordionItem(create_table(df), title="Show data")
    ]

    return figure, accordion


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(CATEGORY_DROPDOWN_ID, "value"),
    Input(TYPE_DROPDOWN_ID, "value")
)
def update_table(value, start_date, end_date, video_category, video_type):
    if video_category == "All":
        video_category = None

    if video_type == "All":
        video_type = None
    else:
        video_type = video_type.lower()

    return build_most_repeated(value, start_date, end_date, video_category, video_type)

@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(CATEGORY_DROPDOWN_ID, "value"),
    State(TYPE_DROPDOWN_ID, "value"),
    prevent_initial_call=True
)
def download_favorite_words_csv(_, value, start_date, end_date, video_category, video_type):
    if video_category == "All":
        video_category = None

    if video_type == "All":
        video_type = None
    else:
        video_type = video_type.lower()

    df = most_repeated_result(value, start_date, end_date, video_category, video_type)
    return dcc.send_data_frame(
        df.to_csv,
        f"favorite_words_{start_date}_to_{end_date}.csv",
        index=False
    )