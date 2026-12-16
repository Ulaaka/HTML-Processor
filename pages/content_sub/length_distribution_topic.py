
import dash_bootstrap_components as dbc
from queries.query_connection import query
from dash import html, dcc, callback, Output, Input, State

from organiser import create_id_name
from visual import (
    table,
    hbar,
    scatter_length_distribution,
    create_card,
    create_date_range,
    create_slider,
    create_dropdown,
    create_download_button,
    create_accordion,
    create_details
)


PAGE_NAME = "length_distribution"
name_dict = create_id_name(page_name=PAGE_NAME)

MAIN_GRAPH_ID = name_dict["graph"] + "_main"
SECOND_GRAPH_ID = name_dict["graph"] + "_second"

MINS_SLIDER_ID = name_dict["slider"]  + "_mins"
COUNT_SLIDER_ID = name_dict["slider"]  + "_count"

DATE_RANGE_ID = name_dict["date_range"]
TYPE_DROPDOWN_ID = name_dict["dropdown"] + "_general"

DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]
ACCORDION_ID = name_dict["accordion"]

def length_distribution_layout():
    card = create_card(name="Video Length Distribution")

    min_max = query.max_video_length()
    _, count_max = query.find_count_max(query.table.copy())

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=query.first_day(),
        last_day=query.last_day(),
        as_row=False
    )

    mins_slider = create_slider(
        id=MINS_SLIDER_ID,
        min_value=0.1,
        max_value=min_max,
        value=[0.1, min_max//4],
        increment=5,
        is_range=True
    )

    counts_slider = create_slider(
        id=COUNT_SLIDER_ID,
        min_value=0,
        max_value=count_max,
        value=[0, count_max//4],
        increment=5,
        is_range=True
    )

    type_dropdown = create_dropdown(
        id=TYPE_DROPDOWN_ID,
        text="Video Type:",
        options=["All", 'Reel', 'Video', 'Unavailable'],
        value="All",
        size=4
    )


    download_button = create_download_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)

    details = create_details(
        row_list=
        [
            mins_slider,
            counts_slider,
            dbc.Row([date_range, type_dropdown])
        ]
    )

    return html.Div([
        card,
        html.Br(),
        details,
        html.Br(),
        dcc.Graph(id=MAIN_GRAPH_ID),
        html.Br(),
        dcc.Graph(id=SECOND_GRAPH_ID),
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])


@callback(
    Output(MAIN_GRAPH_ID, "figure"),
    Output(SECOND_GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(MINS_SLIDER_ID, "value"),
    Input(COUNT_SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(TYPE_DROPDOWN_ID, "value")
)
def update_table(mins_value, counts_value, start_date, end_date, video_type):

    video_type = None if  video_type == "All" else video_type.lower()

    main_df, second_df  = query.video_length_distribution(
        lower_range=start_date,
        upper_range=end_date,
        video_type=video_type,
        min_mins=mins_value[0],
        max_mins=mins_value[1],
        min_count=counts_value[0],
        max_count=counts_value[1]
    )

    figure_main = scatter_length_distribution(
        graph_df=main_df
    )

    figure = hbar(second_df, x="Total", y="range").update_layout(height=420)

    return figure_main, figure, [
        dbc.AccordionItem(table(main_df), title="Show data")
    ]


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(MINS_SLIDER_ID, "value"),
    State(COUNT_SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(TYPE_DROPDOWN_ID, "value"),
    prevent_initial_call=True
)
def download_favorite_words_csv(_, mins_value, counts_value, start_date, end_date, video_type):

    video_type = None if video_type == "All" else video_type.lower()

    df, _ = query.video_length_distribution(
        lower_range=start_date,
        upper_range=end_date,
        video_type=video_type,
        min_count=counts_value[0],
        max_count=counts_value[1],
        min_mins=mins_value[0],
        max_mins=mins_value[1]
    )
    return dcc.send_data_frame(
        df.to_csv,
        f"length_distribution_{start_date}_to_{end_date}.csv",
        index=False
    )
