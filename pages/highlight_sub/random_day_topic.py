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
    create_line_graph,
    create_table,
    create_timeline_videos
)


PAGE_NAME = "random_day"
name_dict = create_id_name(page_name=PAGE_NAME)

SCROLL_ID = name_dict["scroll"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

DAY_STORE_ID = f"{PAGE_NAME}_day"
FILTER_ID = f"{PAGE_NAME}_filter"
GRAPH_ID = f"{PAGE_NAME}_graph"
SEARCH_ID = f"{PAGE_NAME}_search"


def random_day_layout():
    card_page = create_card("Shows Random Day Watch Activity")

    filter_dropdown = create_dropdown(
        id=FILTER_ID,
        text="Filter By",
        options=["Category", "Type"],
        value="Category",
        size=4,
        as_row=True
    )

    scroll_area = create_scroll_area(id=SCROLL_ID)
    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(row_list=[filter_dropdown])

    return dmc.MantineProvider(
        html.Div([
            card_page,
            dcc.Store(id=DAY_STORE_ID, data=get_query().random_date()),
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
def random_day_result(category_or_type, day):
    return get_query().random_day_discovery(
        category_or_type,
        day
    )


@user_cache
def build_random_day(category_or_type, search, day):
    table_df, graph_df = random_day_result(category_or_type, day)
    table_df = table_df.copy()
    graph_df = graph_df.copy()

    figure = create_line_graph(
        graph_df=graph_df,
        chosen=category_or_type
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
    Input(FILTER_ID, "value"),
    Input(SEARCH_ID, "value"),
    State(DAY_STORE_ID, "data")
)
def update(category_or_type, search, day):
    return build_random_day(category_or_type, search, day)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(FILTER_ID, "value"),
    State(SEARCH_ID, "value"),
    State(DAY_STORE_ID, "data"),
    prevent_initial_call=True
)
def download_random_day_csv(_, category_or_type, search, day):
    table_df, _ = random_day_result(category_or_type, day)

    if search:
        table_df = table_df[
            table_df.astype(str)
            .apply(lambda c: c.str.contains(search, case=False, regex=False))
            .any(axis=1)
        ]

    return dcc.send_data_frame(
        table_df.to_csv,
        f"random_day_{day}.csv",
        index=False
    )
