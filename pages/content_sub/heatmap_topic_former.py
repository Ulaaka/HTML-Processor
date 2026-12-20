
import dash_bootstrap_components as dbc
from queries.query_connection import query
from dash import html, dcc, callback, Output, Input, State

from main.organiser import create_id_name
from main.visual import (
    table,
    heatmap_graph,
    create_card,
    create_dropdown,
    create_download_button,
    create_accordion
    )
from main.html_parser import category_mapping


PAGE_NAME = "heatmap_month"
name_dict = create_id_name(page_name=PAGE_NAME)

# Component IDs
GRAPH_ID = name_dict["graph"]
YEAR_DROPDOWN_ID = name_dict["dropdown"] + "_year"
MONTH_DROPDOWN_ID = name_dict["dropdown"] + "_month"
CATEGORY_DROPDOWN_ID = name_dict["dropdown"] + "_category"
TYPE_DROPDOWN_ID = name_dict["dropdown"] + "_type"
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]

def heatmap_layout():
    years = query.all_years()

    card = create_card(name="Watch Activity Heatmap For Selected Month")
    year_dropdown = create_dropdown(
        id=YEAR_DROPDOWN_ID,
        text="Year:",
        options=years,
        value=max(years)
    )
    month_dropdown = create_dropdown(
        id=MONTH_DROPDOWN_ID,
        text="Month:"
    )
    category_dropdown = create_dropdown(
        id=CATEGORY_DROPDOWN_ID,
        text="Category:",
        options=["All"] + list(category_mapping.values()),
        value="All"
    )
    type_dropdown = create_dropdown(
        id=TYPE_DROPDOWN_ID,
        text="Video Type:",
        options=["All", "Video", "Reel", "Unavailable"],
        value="All"
    )
    download_button = create_download_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)

    return html.Div([
        card,
        html.Br(),
        dbc.Row([
            year_dropdown,
            month_dropdown,
            category_dropdown,
            type_dropdown,
        ]),
        html.Br(),
        dcc.Graph(id=GRAPH_ID),
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID),
    ])


@callback(
    Output(MONTH_DROPDOWN_ID, "options"),
    Output(MONTH_DROPDOWN_ID, "value"),
    Input(YEAR_DROPDOWN_ID, "value")
)
def set_months_options(selected_year):
    options = query.all_months(selected_year)
    return options, options[0]


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(CATEGORY_DROPDOWN_ID, "value"),
    Input(TYPE_DROPDOWN_ID, "value"),
    Input(YEAR_DROPDOWN_ID, "value"),
    Input(MONTH_DROPDOWN_ID, "value")
)
def update_graph(video_category, video_type, year, month):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = query.calendar_heatmap(
        year=year,
        month=month,
        video_category=video_category,
        video_type=video_type
    )

    figure = heatmap_graph(
        graph_df=df,
        x_label="Week Number",
        y_label="Week Day"
    )

    return figure, [
        dbc.AccordionItem(table(df), title="Show data")
    ]


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(CATEGORY_DROPDOWN_ID, "value"),
    State(TYPE_DROPDOWN_ID, "value"),
    State(YEAR_DROPDOWN_ID, "value"),
    State(MONTH_DROPDOWN_ID, "value"),
    prevent_initial_call=True
)
def download_heatmap_csv(_, video_category, video_type, year, month):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()

    df = query.calendar_heatmap(
        year=year,
        month=month,
        video_category=video_category,
        video_type=video_type
    )

    return dcc.send_data_frame(
        df.to_csv,
        f"heatmap_{year}_{month}.csv",
        index=False
    )
