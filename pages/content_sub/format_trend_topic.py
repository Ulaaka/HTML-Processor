import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Output, Input, State
from main.html_parser import category_mapping
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_stacked_bar_graph,
    create_table,
    create_card,
    create_dropdown,
    create_button,
    create_accordion,
    create_filter_panel
)


PAGE_NAME = "format_trend"
name_dict = create_id_name(page_name=PAGE_NAME)

GRAPH_ID = name_dict["graph"]
CATEGORY_DROPDOWN_ID = name_dict["dropdown"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]


def format_trend_layout():
    card = create_card(
        "Composition of Video Formats Per Month Over the Entire Duration"
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_DROPDOWN_ID,
        text="Category",
        options=["All"] + list(category_mapping.values()),
        value="All",
        as_row=True
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)

    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(row_list=[category_dropdown])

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
def format_trend_result(video_category):
    return get_query().video_length_trend_over_month(
        video_category=video_category
    )


@user_cache
def build_format_trend(video_category):
    if video_category == "All":
        video_category = None

    df = format_trend_result(video_category)
    df = df.copy()

    df = df.melt(
        id_vars="Video Type",
        var_name="Month",
        value_name="Videos"
    )

    figure = create_stacked_bar_graph(
        df,
        "Video Type",
        x_axis="Month",
        y_axis="Videos",
        hover="Videos"
    )

    return figure, [
        dbc.AccordionItem(create_table(df), title="Show data")
    ]


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(CATEGORY_DROPDOWN_ID, "value")
)
def update_graph(video_category):
    return build_format_trend(video_category)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(CATEGORY_DROPDOWN_ID, "value"),
    prevent_initial_call=True,
)
def download_format_trend_csv(_, video_category):
    if video_category == "All":
        video_category = None

    df = format_trend_result(video_category)

    df = df.melt(
        id_vars="Video Type",
        var_name="Month",
        value_name="Videos"
    )

    return dcc.send_data_frame(
        df.to_csv,
        "format_trend.csv",
        index=False
    )
