
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash import Input, Output, State, callback, dcc, html

from queries.query_connection import query
from visual_functions import table, timestamp_formatter, timeline_videos, block


def rabbit_hole_layout():
    first_day = query.first_day()
    last_day = query.last_day() 

    return dmc.MantineProvider(html.Div([
        dbc.Card("Videos watched in a row with no break longer than 20 minutes.", body=True, className="mt-2"),
        html.Br(),
        dbc.Row([
            dbc.Col([
                html.H6("Date Range:"),
                dcc.DatePickerRange(
                    id="range_timeline",
                    min_date_allowed=first_day,
                    max_date_allowed=last_day,
                    initial_visible_month=last_day,
                    end_date=last_day,
                ),
            ], md=4),
        ]),
        html.Br(),
        dbc.Row(id="blocks_timeline", className="mb-3 g-3"),
        dmc.ScrollArea(html.Div(id="scroll_timeline"), style={"height": "500px"}),
        html.Br(),
        dbc.Row([
            dbc.Col(html.Button("Download CSV", id="download_timeline_btn"), md=2, className="ms-auto text-end"),
        ]),
        dbc.Accordion(id="table_timeline", start_collapsed=True, flush=True),
        dcc.Download(id="download_timeline"),
    ]))


def create_top_list(result):

    header = dbc.CardHeader("The most watched channels in this rabbit hole")
    rows = [
        dbc.ListGroupItem(
            [html.Span([
                html.Strong(html.A(name, href=url, target="_blank", style={"color": "black"})),
                "  ",
                dbc.Badge(category, color="secondary")
                ]),
             html.Span(f"{video} videos")],
             # the gap between items
             className="d-flex justify-content-between align-items-center",
        )
        for name, url,  category, video in zip(result["Channel Name"],result["Channel URL"],  result['category'], result['video'])
    ]

    return dbc.Col(dbc.Card([header, dbc.ListGroup(rows, flush=True)]), md=12)


@callback(
    Output("blocks_timeline", "children"),
    Output("scroll_timeline", "children"),
    Output("table_timeline", "children"),
    Input("range_timeline", "start_date"),
    Input("range_timeline", "end_date"),
)

def update_timeline(start_date, end_date):
    df, top_5, length, minutes, first_video_stamp = query.longest_rabbit_hole(lower_range=start_date, upper_range=end_date)
    scroll = timeline_videos(df, "Name", "Video URL", "Type", "Timestamp", "Channel Name", "Channel URL")

    stats = [
        block(f"{length:,}", "Total Videos"),
        block(timestamp_formatter(minutes), "Total Duration"),
        block(f"{first_video_stamp:%Y-%m-%d, %H:%M}", "First Video at"),
        create_top_list(top_5),
    ]

    return stats, scroll, [dbc.AccordionItem(table(table_df=df, url=["Video URL", "Channel URL"]), title="Show data")]


@callback(
    Output("download_timeline", "data"),
    Input("download_download_timeline_btn", "n_clicks"),
    State("range_timeline", "start_date"),
    State("range_timeline", "end_date"),
    prevent_initial_call=True,
)
def download_rabbit_hole_csv(_, start_date, end_date):
    df = query.longest_rabbit_hole(start_date, end_date)

    if start_date is None:
        start_date = query.first_day()

    if end_date is None:
        end_date = query.last_day()

    return dcc.send_data_frame(df.to_csv, f"longest_rabbit_hole_{start_date}_to_{end_date}.csv", index=False)
