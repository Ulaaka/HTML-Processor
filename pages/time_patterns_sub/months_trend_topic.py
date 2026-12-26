import dash_bootstrap_components as dbc

from dash import Input, Output, State, callback, dcc, html

from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_stacked_bar_graph,
    create_accordion,
    create_card,
    create_button,
    create_dropdown,
    create_slider,
    create_filter_details,
    create_table
)


PAGE_NAME = "months_trend"
name_dict = create_id_name(page_name=PAGE_NAME)

ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SLIDER_ID = f"{PAGE_NAME}_slider"
SHOW_BY_ID = f"{PAGE_NAME}_show_by"
GRAPH_ID = f"{PAGE_NAME}_graph"


def months_trend_layout():
    card_page = create_card("Watch Activity For Each Selected Month")

    slider = create_slider(id=SLIDER_ID, min_value=1, max_value=12, value=4)

    show_by_dropdown = create_dropdown(
        id=SHOW_BY_ID,
        text="Show By",
        options=["Category", "Video Type"],
        value="Category",
        size=4,
        as_row=True
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    details = create_filter_details(
        row_list=[
            slider,
            show_by_dropdown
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
def months_trend_result(chosen, limit):
    return get_query().monthly_trend_updated(
        category_or_type=chosen,
        limit=limit
    )


@user_cache
def build_months_trend(limit, chosen):
    df = months_trend_result(chosen, limit)
    df = df.copy()

    figure = create_stacked_bar_graph(
        df,
        chosen,
        x_axis="Month",
        y_axis="Sub Count",
        hover="Total Count"
    )

    return figure, [
        dbc.AccordionItem(
            create_table(table_df=df),
            title="Show Table"
        )
    ]


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(SHOW_BY_ID, "value")
)
def update_graph(limit, chosen):
    return build_months_trend(limit, chosen)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(SHOW_BY_ID, "value"),
    prevent_initial_call=True
)
def download_month_trend_csv(_, limit, chosen):
    df = months_trend_result(chosen, limit)

    return dcc.send_data_frame(
        df.to_csv,
        f"month_trend_{limit}_months.csv",
        index=False
    )
