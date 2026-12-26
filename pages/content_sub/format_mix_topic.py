import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Output, Input, State
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_table,
    create_pie_graph,
    create_card,
    create_date_range,
    create_dropdown,
    create_button,
    create_filter_panel,
    create_accordion
)
from main.html_parser import category_mapping


PAGE_NAME = "format_mix"
name_dict = create_id_name(page_name=PAGE_NAME)

GRAPH_ID = name_dict["graph"]
DATE_RANGE_ID = name_dict["date_range"]
CATEGORY_DROPDOWN_ID = name_dict["dropdown"] + "_category"
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]


def format_mix_layout():
    card = create_card("Composition of Video Formats During Selected Period")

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

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(
        row_list=[
            dbc.Row(
                [
                    date_range,
                    category_dropdown
                ]
            )
        ]
    )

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
def format_mix_result(category, start_date, end_date):
    return get_query().video_length_preference(
        video_category=category,
        lower_range=start_date,
        upper_range=end_date
    )


@user_cache
def build_format_mix(start_date, end_date, category):
    if category == "All":
        category = None

    df = format_mix_result(category, start_date, end_date)
    df = df.copy()

    figure = create_pie_graph(
        graph_df=df,
        value_col="Total Count",
        name_col="Type"
    )

    return figure, [
        dbc.AccordionItem(create_table(df), title="Show data")
    ]


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(CATEGORY_DROPDOWN_ID, "value")
)
def update_table(start_date, end_date, category):
    return build_format_mix(start_date, end_date, category)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(CATEGORY_DROPDOWN_ID, "value"),
    prevent_initial_call=True
)
def download_format_mix_csv(_, start_date, end_date, category):
    if category == "All":
        category = None

    df = format_mix_result(category, start_date, end_date)

    return dcc.send_data_frame(
        df.to_csv,
        f"format_mix_{start_date}_to_{end_date}.csv",
        index=False
    )
