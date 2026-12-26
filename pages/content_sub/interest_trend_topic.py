import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_bump_graph,
    create_accordion,
    create_card,
    create_button,
    create_dropdown,
    create_slider,
    create_filter_details,
    create_table
)


PAGE_NAME = "interest_trend"
name_dict = create_id_name(page_name=PAGE_NAME)

ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SLIDER_ID = f"{PAGE_NAME}_slider"
YEAR_ID = f"{PAGE_NAME}_year"
TYPE_ID = f"{PAGE_NAME}_type"
GRAPH_ID = f"{PAGE_NAME}_graph"

VIDEO_TYPES = ["All", "Video", "Reel", "Unavailable"]


def interest_trend_layout():
    years = get_query().all_years()
    categories_size = get_query().distinct_categories()

    card_page = create_card("Discover your Top Categories over time")

    slider = create_slider(
        id=SLIDER_ID,
        min_value=3,
        max_value=categories_size,
        value=categories_size // 2
    )

    year_dropdown = create_dropdown(
        id=YEAR_ID,
        text="Year",
        options=["All"] + years,
        value=max(years),
        size=3
    )

    type_dropdown = create_dropdown(
        id=TYPE_ID,
        text="Video Type",
        options=VIDEO_TYPES,
        value="All",
        size=3
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    details = create_filter_details(
        row_list=[
            slider,
            dbc.Row([year_dropdown, type_dropdown])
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
def interest_trend_result(limit, year, video_type):
    return get_query().interest_trend(
        limit,
        year,
        video_type
    )


@user_cache
def build_interest_trend(video_type, year, limit):
    video_type = None if video_type == "All" else video_type.lower()
    year = None if year == "All" else year

    df, interest_top = interest_trend_result(limit, year, video_type)
    df = df.copy()

    x_value = "Month" if year else "Year"
    figure = create_bump_graph(
        df=df,
        x=x_value,
        entity="Video Category",
        rank="Rank",
        top_n=limit,
        highlight=interest_top
    )

    return figure, [
        dbc.AccordionItem(
            create_table(df),
            title="Show data"
        )
    ]


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(TYPE_ID, "value"),
    Input(YEAR_ID, "value"),
    Input(SLIDER_ID, "value")
)
def update_graph(video_type, year, limit):
    return build_interest_trend(video_type, year, limit)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(TYPE_ID, "value"),
    State(YEAR_ID, "value"),
    prevent_initial_call=True
)
def download_interest_trend_csv(_, limit, video_type, year):
    video_type = None if video_type == "All" else video_type.lower()
    year = None if year == "All" else year

    df, _ = interest_trend_result(limit, year, video_type)

    return dcc.send_data_frame(
        df.to_csv,
        f"category_trend_{year}.csv",
        index=False
    )
