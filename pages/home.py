import dash
import dash_bootstrap_components as dbc

from dash import html, dcc, dash_table, Input, Output, callback
from flask import session

from visual import TABLE_STYLE, create_table, create_block
from utils.helpers import get_query
from queries.duckdb.cache import user_cache

dash.register_page(__name__, path="/", name="Home")

URL_COLS = ["Video URL", "Channel URL"]

@user_cache
def load_history():
    df = (
        get_query().history_table
        .rename(columns={
            "video_url": "Video URL",
            "video_name": "Video Name",
            "video_type": "Video Type",
            "video_category": "Video Category",
            "channel_url": "Channel URL",
            "channel_name": "Channel name",
            "time_stamp": "Timestamp",
            "video_length": "Video Length (Mins)",

        })
        .sort_values("Timestamp")
        .drop(columns=["historyID", "user_id"])
    )

    return df

@user_cache
def build_home(search):
    df = load_history()
    return create_table(table_df=df, url=URL_COLS, accordion=False, search=search)


def layout():
    if not session.get("user_info"):
        return dcc.Location(href="/login", id="home_redirect")

    query = get_query()
    total_days = query.total_number_days()
    reel, _, video, _ = query.find_total_videos()
    total_channels = query.total_channels()

    stats = [
        create_block(f"{total_days.days:,}", "Days since the first date", size=3),
        create_block(f"{total_channels:,}", "Total Watched Channels", size=3),
        create_block(f"{reel:,}", "Unique Reels", size=3),
        create_block(f"{video:,}", "Unique Videos", size=3)
    ]

    return html.Div([
        dbc.Row(stats, id="blocks_home", className="mb-3 g-3"),
        dcc.Input(
            id="search_home",
            type="text",
            debounce=True,
            placeholder="Search anything (videos, channel etc...)",
            className="mb-3",
        ),
        dash_table.DataTable(id="table_home", **TABLE_STYLE),
    ])


@callback(
    Output("table_home", "data"),
    Output("table_home", "columns"),
    Input("search_home", "value"),
)
def update_home_table(search):
    return build_home(search)