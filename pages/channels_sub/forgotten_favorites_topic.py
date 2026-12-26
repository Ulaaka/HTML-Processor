
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Output, Input, State
from utils.helpers import get_query
from queries.duckdb.cache import user_cache
from visual import (
    create_table,
    scatter_graph,
    create_card,
    create_slider,
    create_date_range,
    create_button,
    create_accordion,
    create_filter_details
)
from utils.helpers import create_id_name


PAGE_NAME = "forgotten_favorites"
name_dict = create_id_name(page_name=PAGE_NAME)

GRAPH_ID = name_dict["graph"]
SLIDER_ID = name_dict["slider"]
DATE_RANGE_ID = name_dict["date_range"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]


def forgotten_favorites_layout():
    card = create_card(name="Channels You Used Watch a Lot Before (based on neglect score)")

    slider = create_slider(
        id=SLIDER_ID,
        min_value=5,
        max_value=150,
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
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])

@user_cache
def forgotten_favorites_result(value, start_date, end_date):
    df = get_query().the_longest_untouched_channel(
        limit=value,
        lower_range=start_date,
        upper_range=end_date
    )

    figure = scatter_graph(
        graph_df=df,
        x_axis="Since Last Watched",
        y_axis="Total Watch",
        size_value="Neglect Score",
        hover_value="Channel Name"
    )

    return figure, df

@user_cache
def build_forgotten_favorites(value, start_date, end_date):
    fig, df = forgotten_favorites_result(value, start_date, end_date)
    accordion = \
    [
        dbc.AccordionItem(
            create_table(table_df=df, url="URL"),
            title="Show data"
        )
    ]
    return fig, accordion

@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date")
)
def update_table(value, start_date, end_date):
    return build_forgotten_favorites(value, start_date, end_date)

@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    prevent_initial_call=True
)
def download_forgotten_csv(_, value, start_date, end_date):
    _, df = forgotten_favorites_result(value, start_date, end_date)

    return dcc.send_data_frame(
        df.to_csv,
        f"forgotten_favorites_{start_date}_to_{end_date}.csv",
        index=False
    )
