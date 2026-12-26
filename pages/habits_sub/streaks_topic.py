import dash_bootstrap_components as dbc
import pandas as pd
from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_accordion,
    create_card,
    create_date_range,
    create_button,
    create_slider,
    create_filter_details,
    create_streaks_graph,
    create_table
)


PAGE_NAME = "streaks"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
SLIDER_ID = f"{PAGE_NAME}_slider"
GRAPH_ID = f"{PAGE_NAME}_graph"


def streaks_layout():
    card_page = create_card("Longest Streaks During Selected Period")

    slider = create_slider(id=SLIDER_ID, min_value=5, max_value=20, value=10)

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day()
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    details = create_filter_details(
        row_list=[
            slider,
            dbc.Row([date_range])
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
def streaks_result(limit, start_date, end_date):
    return get_query().streak_analysis(
        limit=limit,
        lower_range=start_date,
        upper_range=end_date
    )


@user_cache
def build_streaks(limit, start_date, end_date):
    df = streaks_result(limit, start_date, end_date)
    df = df.copy()

    df = df.assign(
        Start=pd.to_datetime(df["Start"]),
        End=pd.to_datetime(df["End"]) + pd.Timedelta(days=1),
        Streak=[f"{n} days" for n in df["Total Days"]]
    )

    figure = create_streaks_graph(
        graph_df=df,
        x_start="Start",
        x_end="End",
        y_axis="Streak",
        chosen="Total Days"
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
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date")
)
def update_graph(limit, start_date, end_date):
    return build_streaks(limit, start_date, end_date)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    prevent_initial_call=True
)
def download_streak_csv(_, limit, start_date, end_date):
    df = streaks_result(limit, start_date, end_date)

    return dcc.send_data_frame(
        df.to_csv,
        f"streaks_{start_date}_to_{end_date}.csv",
        index=False
    )
