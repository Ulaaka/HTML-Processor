import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash import Input, Output, State, callback, dcc, html

from organiser import create_id_name
from queries.query_connection import query
from visual import (
    create_accordion,
    create_card,
    create_date_range,
    create_download_button,
    create_scroll_area,
    table,
    timeline_channel,
)


PAGE_NAME = "channel_month"
name_dict = create_id_name(page_name=PAGE_NAME)

SCROLL_ID = name_dict["scroll"]
DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]


def channel_month_layout():
    download_button = create_download_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    scroll_area = create_scroll_area(id=SCROLL_ID)

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=query.first_day(),
        last_day=query.last_day(),
    )

    card_page = create_card(name="Most Watched Channels For Each Month")

    return dmc.MantineProvider(
        html.Div([
            card_page,
            html.Br(),
            date_range,
            html.Br(),
            scroll_area,
            html.Br(),
            download_button,
            accordion,
            dcc.Download(id=DOWNLOAD_ID),
        ])
    )


@callback(
    Output(SCROLL_ID, "children"),
    Output(ACCORDION_ID, "children"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
)
def update_table(start_date, end_date):
    df = query.most_watched_channel_per_month(
        lower_range=start_date,
        upper_range=end_date,
    )

    scroll = timeline_channel(
        df,
        "Channel Name",
        "Channel URL",
        "Category",
        "Total Watch",
        "Year - Month",
    )

    return scroll, [
        dbc.AccordionItem(
            table(df, url="Channel URL"),
            title="Show data"
        )
    ]


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    prevent_initial_call=True,
)
def download_channel_month_csv(_, start_date, end_date):
    df = query.most_watched_channel_per_month(
        lower_range=start_date,
        upper_range=end_date,
    )

    return dcc.send_data_frame(
        df.to_csv,
        f"channel_month_{start_date}_to_{end_date}.csv",
        index=False,
    )