import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query

from main.visual import (
    create_accordion,
    create_card,
    create_date_range,
    create_button,
    create_dropdown,
    create_slider,
    create_filter_details,
    create_pie_graph,
    create_table
)


PAGE_NAME = "interests"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SLIDER_ID = f"{PAGE_NAME}_slider"
TYPE_ID = f"{PAGE_NAME}_type"
GRAPH_ID = f"{PAGE_NAME}_graph"

VIDEO_TYPES = ["All", "Video", "Reel", "Unavailable"]


def interests_layout():
    categories_size = get_query().distinct_categories()

    card_page = create_card("Video Category Count During Selected Period")

    slider = create_slider(id=SLIDER_ID, min_value=3, max_value=categories_size, value=10)

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False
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
            dbc.Row([date_range, type_dropdown])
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


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(TYPE_ID, "value")
)
def update_table(value, start_date, end_date, video_type):
    video_type = None if video_type == "All" else video_type.lower()

    df = get_query().interest_analysis(
        limit=value,
        video_type=video_type,
        lower_range=start_date,
        upper_range=end_date
    )

    figure = create_pie_graph(graph_df=df, value_col="Total Count", name_col="Category")

    return figure, [
        dbc.AccordionItem(
            create_table(df),
            title="Show data"
        )
    ]


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(TYPE_ID, "value"),
    prevent_initial_call=True
)
def download_category_count_csv(_, value, start_date, end_date, video_type):
    video_type = None if video_type == "All" else video_type.lower()

    df = get_query().interest_analysis(
        limit=value,
        video_type=video_type,
        lower_range=start_date,
        upper_range=end_date
    )

    return dcc.send_data_frame(
        df.to_csv,
        f"category_count_{start_date}_to_{end_date}.csv",
        index=False
    )
