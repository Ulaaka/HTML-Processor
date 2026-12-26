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


PAGE_NAME = "years_trend"
name_dict = create_id_name(page_name=PAGE_NAME)

ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SHOW_BY_ID = f"{PAGE_NAME}_show_by"
GRAPH_ID = f"{PAGE_NAME}_graph"


def years_trend_layout():
    card_page = create_card("Watch Activity For All Years")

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
    filter_panel = create_filter_panel(row_list=[show_by_dropdown])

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
def years_trend_result(chosen):
    return get_query().yearly_trend_update(
        category_or_type=chosen
    )


@user_cache
def build_years_trend(chosen):
    df = years_trend_result(chosen)
    df = df.copy()

    figure = create_stacked_bar_graph(
        df,
        chosen,
        x_axis="Year",
        y_axis="Sub Count",
        hover=["Total Count", "Year Start", "Year End"]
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
    Input(SHOW_BY_ID, "value")
)
def update_graph(chosen):
    return build_years_trend(chosen)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SHOW_BY_ID, "value"),
    prevent_initial_call=True
)
def download_year_trend_csv(_, chosen):
    df = years_trend_result(chosen)

    return dcc.send_data_frame(df.to_csv, "year_trend_all_years.csv", index=False)
