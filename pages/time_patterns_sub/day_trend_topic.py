import dash_bootstrap_components as dbc
import dash_mantine_components as dmc

from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_accordion,
    create_card,
    create_button,
    create_dropdown,
    create_scroll_area,
    create_filter_panel,
    create_single_day,
    create_line_graph,
    create_table,
    create_timeline_videos
)


PAGE_NAME = "day_trend"
name_dict = create_id_name(page_name=PAGE_NAME)

SCROLL_ID = name_dict["scroll"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

DAY_ID = f"{PAGE_NAME}_day"
FILTER_ID = f"{PAGE_NAME}_filter"
GRAPH_ID = f"{PAGE_NAME}_graph"
SEARCH_ID = f"{PAGE_NAME}_search"


def day_trend_layout():
    first_day = get_query().first_day()
    last_day = get_query().last_day()

    card_page = create_card(name="Watch Activity For Selected Day By Hour")

    day_picker = create_single_day(DAY_ID, first_day, last_day, "Day")

    filter_dropdown = create_dropdown(
        id=FILTER_ID,
        text="Filter By",
        options=["Category", "Type"],
        value="Category",
        size=4
    )

    scroll_area = create_scroll_area(id=SCROLL_ID)
    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(row_list=[dbc.Row([day_picker, filter_dropdown])])

    return dmc.MantineProvider(
        html.Div([
            card_page,
            html.Br(),
            filter_panel,
            html.Br(),
            dcc.Graph(id=GRAPH_ID),
            html.Br(),
            scroll_area,
            html.Br(),
            dcc.Input(id=SEARCH_ID, type="text", placeholder="Search"),
            html.Br(),
            html.Br(),
            download_button,
            accordion,
            dcc.Download(id=DOWNLOAD_ID)
        ])
    )


@user_cache
def day_trend_result(category_or_type, day):
    return get_query().random_day_discovery(
        category_or_type,
        day
    )


@user_cache
def build_day_trend(day, category_or_type, search):
    table_df, graph_df = day_trend_result(category_or_type, day)
    table_df = table_df.copy()
    graph_df = graph_df.copy()

    figure = create_line_graph(
        graph_df=graph_df,
        chosen=category_or_type,
        title=f"Activity counts by hour on {day}"
    )

    scroll = create_timeline_videos(
        table_df,
        "Name",
        "Video URL",
        "Type",
        "Timestamp",
        "Channel Name",
        "Channel URL"
    )

    return figure, scroll, [
        dbc.AccordionItem(
            create_table(table_df, url=["Video URL", "Channel URL"], search=search),
            title="Show Table"
        )
    ]


@callback(
    Output(GRAPH_ID, "figure"),
    Output(SCROLL_ID, "children"),
    Output(ACCORDION_ID, "children"),
    Input(DAY_ID, "date"),
    Input(FILTER_ID, "value"),
    Input(SEARCH_ID, "value")
)
def update(day, category_or_type, search):
    return build_day_trend(day, category_or_type, search)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(DAY_ID, "date"),
    State(FILTER_ID, "value"),
    State(SEARCH_ID, "value"),
    prevent_initial_call=True
)
def download_day_trend_csv(_, day, category_or_type, search):
    table_df, _ = day_trend_result(category_or_type, day)

    if search:
        table_df = table_df[
            table_df.astype(str)
            .apply(lambda c: c.str.contains(search, case=False, regex=False))
            .any(axis=1)
        ]

    return dcc.send_data_frame(
        table_df.to_csv,
        f"day_trend_{day}.csv",
        index=False
    )
