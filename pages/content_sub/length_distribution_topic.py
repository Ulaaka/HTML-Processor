import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Output, Input, State
from main.html_parser import category_mapping
from utils.helpers import create_id_name, get_query
from visual import create_graph_card, style_graph
from queries.duckdb.cache import user_cache
from visual import (
    create_table,
    create_horizontal_bar_graph,
    create_scatter_length_distribution_graph,
    create_card,
    create_date_range,
    create_dropdown,
    create_button,
    create_accordion,
    create_filter_details,
    create_number_range
)


PAGE_NAME = "length_distribution"
name_dict = create_id_name(page_name=PAGE_NAME)

MAIN_GRAPH_ID = name_dict["graph"] + "_main"
SECOND_GRAPH_ID = name_dict["graph"] + "_second"

MINS_MIN_ID = name_dict["slider"] + "_mins_min"
MINS_MAX_ID = name_dict["slider"] + "_mins_max"

COUNT_MIN_ID = name_dict["slider"] + "_count_min"
COUNT_MAX_ID = name_dict["slider"] + "_count_max"

DATE_RANGE_ID = name_dict["date_range"]
TYPE_DROPDOWN_ID = name_dict["dropdown"] + "_type"
CATEGORY_DROPDOWN_ID = name_dict["dropdown"] + "_category"

DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]


def length_distribution_layout():

    card = create_card("Video Length Distribution")

    min_max = get_query().max_video_length()
    _, count_max = get_query().find_count_max(get_query().history_table.copy())

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False
    )

    mins_filter = create_number_range(
        "Video Length (mins)",
        MINS_MIN_ID,
        MINS_MAX_ID,
        [0, min_max]
    )

    counts_filter = create_number_range(
        "View Count",
        COUNT_MIN_ID,
        COUNT_MAX_ID,
        [0, count_max]
    )

    type_dropdown = create_dropdown(
        id=TYPE_DROPDOWN_ID,
        text="Video Type",
        options=["All", "Reel", "Video", "Unavailable"],
        value="All",
        size=4
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_DROPDOWN_ID,
        text="Video Category",
        options=["All"] + list(category_mapping.values()),
        value="All",
        size=4
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)

    details = create_filter_details(
        row_list=[
            dbc.Row([mins_filter, counts_filter], className="g-3 mb-3"),
            dbc.Row([date_range, type_dropdown, category_dropdown])
        ]
    )

    graphs_combined = \
        dbc.Row([
            create_graph_card("Length vs views", MAIN_GRAPH_ID, 6),
            create_graph_card("By length range", SECOND_GRAPH_ID, 6),
        ], className="g-3")

    return html.Div([
        card,
        html.Br(),
        details,
        html.Br(),
        graphs_combined,
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])

@user_cache
def length_distribution_result(
    start_date, end_date,
    video_type, video_category,
    min_count, max_count,
    min_mins, max_mins
):
    main_df, second_df = get_query().video_length_distribution(
        lower_range=start_date,
        upper_range=end_date,
        video_type=video_type,
        video_category=video_category,
        min_count=min_count,
        max_count=max_count,
        min_mins=min_mins,
        max_mins=max_mins
    )

    return main_df, second_df

@user_cache
def build_length_distribution(
    start_date, end_date,
    video_type, video_category,
    min_count, max_count,
    min_mins, max_mins
):
    main_df, second_df = length_distribution_result(
        start_date, end_date, video_type, video_category,
        min_count, max_count, min_mins, max_mins
    )

    figure_main = style_graph(
        create_scatter_length_distribution_graph(graph_df=main_df.copy()),
        height=420
    )

    figure_second = style_graph(
        create_horizontal_bar_graph(second_df.copy(), x="Total", y="range"),
        height=420
    )

    accordion = [
        dbc.AccordionItem(create_table(main_df.copy()), title="Show data")
    ]

    return figure_main, figure_second, accordion

@callback(
    Output(MAIN_GRAPH_ID, "figure"),
    Output(SECOND_GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(MINS_MIN_ID, "value"),
    Input(MINS_MAX_ID, "value"),
    Input(COUNT_MIN_ID, "value"),
    Input(COUNT_MAX_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(TYPE_DROPDOWN_ID, "value"),
    Input(CATEGORY_DROPDOWN_ID, "value")
)
def update_table(
    min_mins, max_mins,
    min_count, max_count,
    start_date, end_date,
    video_type, video_category
):

    video_type = None if video_type == "All" else video_type.lower()
    video_category = None if video_category == "All" else video_category

    if (
        min_mins is None or max_mins is None
        or min_count is None or max_count is None
        or min_mins > max_mins
        or min_count > max_count
    ):
        return {}, {}, []

    return build_length_distribution(
            start_date, end_date, video_type, video_category,
            min_count, max_count, min_mins, max_mins
        )

@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(MINS_MIN_ID, "value"),
    State(MINS_MAX_ID, "value"),
    State(COUNT_MIN_ID, "value"),
    State(COUNT_MAX_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(TYPE_DROPDOWN_ID, "value"),
    State(CATEGORY_DROPDOWN_ID, "value"),
    prevent_initial_call=True
)
def download_favorite_words_csv(
    _, min_mins, max_mins,
    min_count, max_count,
    start_date, end_date,
    video_type, video_category
):

    video_type = None if video_type == "All" else video_type.lower()
    video_category = None if video_category == "All" else video_category

    if (
        min_mins is None or max_mins is None
        or min_count is None or max_count is None
        or min_mins > max_mins
        or min_count > max_count
    ):
        return None

    df, _ = length_distribution_result(
        start_date, end_date, video_type, video_category,
        min_count, max_count, min_mins, max_mins
    )

    return dcc.send_data_frame(
        df.to_csv,
        f"length_distribution_{start_date}_to_{end_date}.csv",
        index=False
    )
