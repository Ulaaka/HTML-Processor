from dash import Input, Output, State, callback, dash_table, dcc, html
import dash_bootstrap_components as dbc
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    TABLE_STYLE,
    create_card,
    create_date_range,
    create_button,
    create_filter_panel,
    create_table
)


PAGE_NAME = "unavailable"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SEARCH_ID = f"{PAGE_NAME}_search"
TABLE_ID = f"{PAGE_NAME}_table"


def unavailable_layout():
    card_page = create_card("Unavailable Videos During Selected Period")

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day()
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    filter_panel = create_filter_panel(row_list=[date_range])

    return html.Div([
        card_page,
        html.Br(),
        filter_panel,
        html.Br(),
        dcc.Input(id=SEARCH_ID, type="text", placeholder="Search"),
        html.Br(),
        html.Br(),
        download_button,
        dash_table.DataTable(id=TABLE_ID, **TABLE_STYLE),
        dcc.Download(id=DOWNLOAD_ID)
    ])


@user_cache
def unavailable_result(start_date, end_date):
    return get_query().unavailable_videos(
        lower_range=start_date,
        upper_range=end_date
    )


@user_cache
def build_unavailable(search, start_date, end_date):
    df = unavailable_result(start_date, end_date)
    df = df.copy()

    data, cols = create_table(table_df=df, url="Channel URL", search=search, accordion=False)

    return data, cols


@callback(
    Output(TABLE_ID, "data"),
    Output(TABLE_ID, "columns"),
    Input(SEARCH_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date")
)
def update_table(search, start_date, end_date):
    return build_unavailable(search, start_date, end_date)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SEARCH_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    prevent_initial_call=True
)
def download_unavailable_csv(_, search, start_date, end_date):
    df = unavailable_result(start_date, end_date)

    if search:
        df = df[
            df.astype(str)
            .apply(lambda c: c.str.contains(search, case=False, regex=False))
            .any(axis=1)
        ]

    return dcc.send_data_frame(
        df.to_csv,
        f"unavailable_videos_{start_date}_to_{end_date}.csv",
        index=False
    )
