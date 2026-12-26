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
    create_filter_panel,
    create_table
)


PAGE_NAME = "quarters_trend"
name_dict = create_id_name(page_name=PAGE_NAME)

ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

YEAR_ID = f"{PAGE_NAME}_year"
SHOW_BY_ID = f"{PAGE_NAME}_show_by"
GRAPH_ID = f"{PAGE_NAME}_graph"


def quarters_trend_layout():
    years = get_query().all_years()

    card_page = create_card("Watch Activity For Selected Year By Quarters")

    year_dropdown = create_dropdown(
        id=YEAR_ID,
        text="Year",
        options=years,
        value=max(years),
        size=4
    )

    show_by_dropdown = create_dropdown(
        id=SHOW_BY_ID,
        text="Show By",
        options=["Category", "Video Type"],
        value="Category",
        size=4
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(row_list=[dbc.Row([year_dropdown, show_by_dropdown])])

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
def quarters_trend_result(chosen, year):
    return get_query().quarter_trend_updated(
        category_or_type=chosen,
        year=year
    )


@user_cache
def build_quarters_trend(year, chosen):
    df = quarters_trend_result(chosen, year)
    df = df.copy()

    figure = create_stacked_bar_graph(
        df,
        chosen,
        x_axis="Year-Quarter",
        y_axis="Sub Count",
        hover=["Total Count", "Start Date", "End Date"]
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
    Input(YEAR_ID, "value"),
    Input(SHOW_BY_ID, "value")
)
def update_graph(year, chosen):
    return build_quarters_trend(year, chosen)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(YEAR_ID, "value"),
    State(SHOW_BY_ID, "value"),
    prevent_initial_call=True
)
def download_quarter_trend_csv(_, year, chosen):
    df = quarters_trend_result(chosen, year)

    return dcc.send_data_frame(
        df.to_csv,
        f"quarter_trend_{year}.csv",
        index=False
    )
