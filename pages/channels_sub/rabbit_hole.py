
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query, timestamp_formatter
from queries.duckdb.cache import user_cache
from visual import (
    create_table,
    create_timeline_videos,
    create_block,
    create_button,
    create_row_3,
    create_filter_panel,
    create_accordion,
    create_scroll_area,
    create_date_range,
    create_card
)

from time import perf_counter


PAGE_NAME = "rabbit_hole"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
SCROLL_ID = name_dict["scroll"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]
BLOCKS_ID = name_dict["blocks"]


def rabbit_hole_layout():
    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day()
    )

    card = create_card(
        name="Videos watched in a row with no break longer than 20 minutes"
    )

    scroll_area = create_scroll_area(id=SCROLL_ID)
    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    row_of_3 = create_row_3(id=BLOCKS_ID)
    filter_panel = create_filter_panel(row_list=[date_range])

    return dmc.MantineProvider(html.Div([
        card,
        html.Br(),
        filter_panel,
        html.Br(),
        row_of_3,
        scroll_area,
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ]))


def create_top_list(result):
    header = dbc.CardHeader("The most watched channels in this rabbit hole")

    rows = [
        dbc.ListGroupItem(
            [
                html.Span([
                    html.Strong(
                        html.A(
                            name,
                            href=url,
                            target="_blank",
                            style={"color": "var(--text)"}
                        )
                    ),
                    "  ",
                    dbc.Badge(category, color="secondary")
                ]),
                html.Span(f"{video} videos")
            ],
            className="d-flex justify-content-between align-items-center",
        )
        for name, url, category, video in zip(
            result["Channel Name"],
            result["Channel URL"],
            result["category"],
            result["video"]
        )
    ]

    return dbc.Col(
        dbc.Card([header, dbc.ListGroup(rows, flush=True)]),
        md=12
    )

@user_cache
def rabbit_hole_result(start_date, end_date):
    return get_query().longest_rabbit_hole(start_date, end_date)

@user_cache
def build_rabbit_hole(start_date, end_date):
    df, top_5, length, minutes, first_video_stamp = rabbit_hole_result(start_date, end_date)

    scroll = create_timeline_videos(
        df,
        "Name",
        "Video URL",
        "Type",
        "Timestamp",
        "Channel Name",
        "Channel URL",
    )
    stats = [
        create_block(f"{length:,}", "Total Videos"),
        create_block(timestamp_formatter(minutes), "Total Duration"),
        create_block(f"{first_video_stamp:%Y-%m-%d, %H:%M}", "First Video at"),
        create_top_list(top_5),
    ]
    accordion = [
        dbc.AccordionItem(
            create_table(table_df=df, url=["Video URL", "Channel URL"]),
            title="Show data",
        )
    ]
    return stats, scroll, accordion

@callback(
    Output(BLOCKS_ID, "children"),
    Output(SCROLL_ID, "children"),
    Output(ACCORDION_ID, "children"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
)
def update_timeline(start_date, end_date):
    return build_rabbit_hole(start_date, end_date)

@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    prevent_initial_call=True
)
def download_rabbit_hole_csv(_, start_date, end_date):
    df = rabbit_hole_result(start_date, end_date)[0]

    return dcc.send_data_frame(
        df.to_csv,
        f"longest_rabbit_hole_{start_date}_to_{end_date}.csv",
        index=False
    )
