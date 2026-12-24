import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash import Input, Output, callback, dcc, html
from utils.helpers import create_id_name, get_query

from main.visual import (
    create_card,
    create_button,
    create_table,
    create_timeline_channel,
    create_accordion,
    create_scroll_area
)


PAGE_NAME = "channel_month"
name_dict = create_id_name(page_name=PAGE_NAME)

SCROLL_ID = name_dict["scroll"]
DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]


def channel_month_layout():
    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    scroll_area = create_scroll_area(id=SCROLL_ID)
    card_page = create_card(name="Most Watched Channels For Each Month")

    return dmc.MantineProvider(
        html.Div([
            card_page,
            html.Br(),
            scroll_area,
            html.Br(),
            download_button,
            accordion,
            dcc.Download(id=DOWNLOAD_ID)
        ])
    )


@callback(
    Output(SCROLL_ID, "children"),
    Output(ACCORDION_ID, "children")
)
def update_table():
    df = get_query().most_watched_channel_per_month()

    scroll = create_timeline_channel(
        df,
        "Channel Name",
        "Channel URL",
        "Category",
        "Total Watch",
        "Year - Month"
    )

    return scroll, [
        dbc.AccordionItem(
            create_table(df, url="Channel URL"),
            title="Show data"
        )
    ]


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    prevent_initial_call=True
)
def download_channel_month_csv(_):
    df = get_query().most_watched_channel_per_month()

    return dcc.send_data_frame(
        df.to_csv,
        f"channel_month.csv",
        index=False
    )