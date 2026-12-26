
import dash_bootstrap_components as dbc
from utils.helpers import get_query
from dash import html, dcc, callback, Output, Input, State
from queries.duckdb.cache import user_cache
from visual import (
    create_table,
    create_tree_map_graph,
    create_pareto_graph,
    create_card,
    create_slider,
    create_date_range,
    create_button,
    create_accordion,
    create_filter_details
)
from utils.helpers import create_id_name


PAGE_NAME = "most_watched_channels"
name_dict = create_id_name(page_name=PAGE_NAME)

GRAPH_ID = name_dict["graph"]
PARETO_GRAPH_ID = name_dict["graph"] + "_pareto"
SLIDER_ID = name_dict["slider"]
DATE_RANGE_ID = name_dict["date_range"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]


def most_watched_layout():
    card = create_card(name="Most Watched Channels During Selected Period")

    slider = create_slider(
        id=SLIDER_ID,
        min_value=5,
        max_value=100,
        value=20,
        increment=5
    )

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        name="Date Range"
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)

    details = create_filter_details(row_list=[slider, date_range])

    return html.Div([
        card,
        html.Br(),
        details,
        html.Br(),
        dcc.Graph(id=GRAPH_ID),
        html.Br(),
        dcc.Graph(id=PARETO_GRAPH_ID),
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])

@user_cache
def tree_map_result(value, start_date, end_date):
    df_tree_map = get_query().most_watched_channel_alternative(
        limit=value,
        lower_range=start_date,
        upper_range=end_date
    )

    fig_tree_map = create_tree_map_graph(
        df_tree_map,
        constant="Channels",
        layer_list=["Channel Name", "Type"],
        value="Total Watch",
        color="Total Watch"
    )

    return fig_tree_map, df_tree_map

@user_cache
def pareto_result(*args):
    value, start_date, end_date = args
    df_pareto = get_query().the_most_watched_channel_pareto(
        limit=value,
        lower_range=start_date,
        upper_range=end_date
    )

    fig_pareto = create_pareto_graph(
        df_pareto,
        x_axis="Channel Name",
        y_axis_bar="Total Watch",
        y_axis_line="cum_pct"
    )

    return fig_pareto, df_pareto

@user_cache
def build_most_watched(*args):
    tree_map_graph, tree_map_df = tree_map_result(*args)
    pareto_graph, _ = pareto_result(*args)
    accordion = \
    [
        dbc.AccordionItem(
            create_table(table_df=tree_map_df, url="URL"),
            title="Show data"
        )
    ]

    return tree_map_graph, pareto_graph, accordion

@callback(
    Output(GRAPH_ID, "figure"),
    Output(PARETO_GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date")
)

def update_table(*args):
    return build_most_watched(*args)

@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    prevent_initial_call=True
)
def download_most_watched_channels_csv(_, value, start_date, end_date):
    _, df = tree_map_result(value, start_date, end_date)

    return dcc.send_data_frame(
        df.to_csv,
        f"most_watched_channels_{start_date}_to_{end_date}.csv",
        index=False
    )
