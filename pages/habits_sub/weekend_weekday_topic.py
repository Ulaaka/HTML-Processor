import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html

from organiser import create_id_name
from queries.query_connection import query
from visual import (
    create_accordion,
    create_card,
    create_date_range,
    create_download_button,
    create_dropdown,
    create_filter_panel,
    dot_plot,
    table
)


PAGE_NAME = "weekend_weekday"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

FILTER_ID = f"{PAGE_NAME}_filter"
GRAPH_ID = f"{PAGE_NAME}_graph"


def weekend_weekday_layout():
    card_page = create_card(name="Comparison of Weekday and Weekend During Selected Period")

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=query.first_day(),
        last_day=query.last_day(),
        as_row=False
    )

    filter_dropdown = create_dropdown(
        id=FILTER_ID,
        text="Filter By:",
        options=["Category", "Type"],
        value="Category",
        size=4
    )

    download_button = create_download_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(row_list=[dbc.Row([date_range, filter_dropdown])])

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


@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(FILTER_ID, "value")
)
def update_graph(start_date, end_date, category_or_type):
    df = query.weekday_vs_weekend(
        category_or_type=category_or_type,
        lower_range=start_date,
        upper_range=end_date
    )

    figure = dot_plot(
        df=df,
        label=category_or_type,
        series=["Weekday Average", "Weekend Average"],
        names=["Weekday", "Weekend"],
        sort_by="Weekend Average",
        log=False
    )

    return figure, [
        dbc.AccordionItem(
            table(table_df=df),
            title="Show Table"
        )
    ]


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(FILTER_ID, "value"),
    prevent_initial_call=True
)
def download_weekend_weekday_csv(_, start_date, end_date, category_or_type):
    df = query.weekday_vs_weekend(
        category_or_type=category_or_type,
        lower_range=start_date,
        upper_range=end_date,
    )

    df = df.melt(id_vars=category_or_type, var_name="Day type", value_name="Average")

    return dcc.send_data_frame(
        df.to_csv,
        f"weekend_weekday_{start_date}_to_{end_date}.csv",
        index=False
    )