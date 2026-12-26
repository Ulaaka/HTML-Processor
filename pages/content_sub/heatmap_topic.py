import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
from main.html_parser import category_mapping
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_accordion,
    create_card,
    create_button,
    create_dropdown,
    create_filter_panel,
    create_calendar_heatmap_graph,
    create_table
)

PAGE_NAME = "heatmap"
name_dict = create_id_name(page_name=PAGE_NAME)

ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

YEAR_ID = f"{PAGE_NAME}_year"
CATEGORY_ID = f"{PAGE_NAME}_category"
TYPE_ID = f"{PAGE_NAME}_type"
GRAPH_ID = f"{PAGE_NAME}_graph"

VIDEO_TYPES = ["All", "Video", "Reel", "Unavailable"]


def heatmap_layout():
    years = get_query().all_years()

    card_page = create_card("Watch Activity Heatmap For Selected Year")

    year_dropdown = create_dropdown(
        id=YEAR_ID,
        text="Year",
        options=["All"] + years,
        value=max(years),
        size=3
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_ID,
        text="Category",
        options=["All"] + list(category_mapping.values()),
        value="All",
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
    filter_panel = create_filter_panel(row_list=[dbc.Row([year_dropdown, category_dropdown, type_dropdown])])

    return html.Div([
        card_page,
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
def heatmap_result(year, video_category, video_type):
    df = get_query().calendar_heatmap_generic(
        year=year,
        video_category=video_category,
        video_type=video_type,
    )
    figure = create_calendar_heatmap_graph(df, "Date", "Total Count")
    return figure, df


@user_cache
def build_heat_map(video_category, video_type, year):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()
    year = None if year == "All" else year

    figure, df = heatmap_result(year, video_category, video_type)
    accordion = \
    [
        dbc.AccordionItem(
            create_table(df.copy()),
            title="Show data"
        )
    ]
    return figure, accordion

@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(CATEGORY_ID, "value"),
    Input(TYPE_ID, "value"),
    Input(YEAR_ID, "value")
)
def update_graph(video_category, video_type, year):
    return build_heat_map(video_category, video_type, year)

@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(CATEGORY_ID, "value"),
    State(TYPE_ID, "value"),
    State(YEAR_ID, "value"),
    prevent_initial_call=True
)
def download_heatmap_csv(_, video_category, video_type, year):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()
    year = None if year == "All" else year

    _, df = heatmap_result(year, video_category, video_type)

    return dcc.send_data_frame(
        df.to_csv,
        f"heatmap_{year}.csv",
        index=False
    )