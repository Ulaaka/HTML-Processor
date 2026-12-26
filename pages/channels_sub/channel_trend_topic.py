import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Output, Input, State
from utils.helpers import get_query
from queries.duckdb.cache import user_cache
from visual import (
    create_table,
    create_bump_graph,
    create_dropdown,
    create_button,
    create_filter_details,
    create_accordion,
    create_slider,
    create_card
)
from utils.helpers import create_id_name
from main.html_parser import category_mapping


PAGE_NAME = "channel_trend"
name_dict = create_id_name(PAGE_NAME)

GRAPH_ID = name_dict["graph"]
SLIDER_ID = name_dict["slider"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

YEAR_DROPDOWN_ID = f'{name_dict["dropdown"]}_year'
TYPE_DROPDOWN_ID = f'{name_dict["dropdown"]}_type'
CATEGORY_DROPDOWN_ID = f'{name_dict["dropdown"]}_category'


def channel_trend_layout():
    years = get_query().all_years()

    slider = create_slider(
        id=SLIDER_ID,
        min_value=5,
        max_value=40,
        value=20,
        increment=5
    )

    card = create_card(name="Watch Activity Heatmap For Selected Month")

    year_dropdown = create_dropdown(
        id=YEAR_DROPDOWN_ID,
        text="Year",
        options=["All"] + years,
        value=max(years)
    )

    type_dropdown = create_dropdown(
        id=TYPE_DROPDOWN_ID,
        text="Video Type",
        options=["All", "Video", "Reel", "Unavailable"],
        value="All"
    )

    category_dropdown = create_dropdown(
        id=CATEGORY_DROPDOWN_ID,
        text="Category",
        options=["All"] + list(category_mapping.values()),
        value="All"
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    details = create_filter_details(
        row_list=
        [
            slider,
            dbc.Row(
                [
                    year_dropdown,
                    category_dropdown,
                    type_dropdown
                ]
            )
        ]
    )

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
def channel_trend_result(video_category, video_type, year, limit):
    df, channels_top = get_query().channel_trend(
        limit=limit,
        year=year,
        video_category=video_category,
        video_type=video_type
    )
    return df, channels_top

@user_cache
def build_channel_trend(video_category, video_type, year, limit, x_value):
    df, channels_top = channel_trend_result(video_category, video_type, year, limit)
    figure = create_bump_graph(
        df=df,
        x=x_value,
        entity="Channel Name",
        rank="Rank",
        top_n=limit,
        highlight=channels_top
    )

    accordion = \
    [
        dbc.AccordionItem(
            create_table(df, url="Channel URL"),
            title="Show data"
        )
    ]
    return figure, accordion

@callback(
    Output(GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Input(CATEGORY_DROPDOWN_ID, "value"),
    Input(TYPE_DROPDOWN_ID, "value"),
    Input(YEAR_DROPDOWN_ID, "value"),
    Input(SLIDER_ID, "value")
)
def update_graph(video_category, video_type, year, limit):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()
    year = None if year == "All" else year
    x_value = "Month" if year else "Year"

    return build_channel_trend(video_category, video_type, year, limit, x_value)

@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(CATEGORY_DROPDOWN_ID, "value"),
    State(TYPE_DROPDOWN_ID, "value"),
    State(YEAR_DROPDOWN_ID, "value"),
    prevent_initial_call=True
)
def download_channel_trend_csv(_, limit, video_category, video_type, year):
    video_category = None if video_category == "All" else video_category
    video_type = None if video_type == "All" else video_type.lower()
    year = None if year == "All" else year

    df, _ = get_query().channel_trend(
        limit=limit,
        year=year,
        video_category=video_category,
        video_type=video_type
    )

    return dcc.send_data_frame(
        df.to_csv,
        f"channel_trend_{year}.csv",
        index=False
    )