
import dash_bootstrap_components as dbc
from queries.query_connection import query
from dash import html, dcc, callback, Output, Input, State

from main.organiser import create_id_name
from main.visual import (
    table,
    pie_graph,
    create_card,
    create_date_range,
    create_dropdown,
    create_download_button,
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
    card = create_card(name="Composition of Video Formats During Selected Period")

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=query.first_day(),
        last_day=query.last_day(),
        as_row=False
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_DROPDOWN_ID,
        text="Category",
        options=["All"] + list(category_mapping.values()),
        value="All"
    )

    download_button = create_download_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(
        row_list=
        [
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


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(CATEGORY_DROPDOWN_ID, "value")
)
def update_table(start_date, end_date, category):
    if category == "All":
        category = None

    df = query.video_length_preference(
        video_category=category,
        lower_range=start_date,
        upper_range=end_date
    )

    figure = pie_graph(
        graph_df=df,
        value_col=df["Total Count"],
        name_col=df["Type"]
    )

    return figure, [
        dbc.AccordionItem(table(df), title="Show data")
    ]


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

    df = query.video_length_preference(
        video_category=category,
        lower_range=start_date,
        upper_range=end_date
    )

    return dcc.send_data_frame(
        df.to_csv,
        f"format_mix_{start_date}_to_{end_date}.csv",
        index=False
    )
