import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache
from visual import (
    create_accordion,
    create_block,
    create_button,
    create_card,
    create_date_range,
    create_dropdown,
    create_filter_details,
    create_horizontal_bar_graph,
    create_slider,
    create_stacked_bar_graph,
    create_table,
    create_graph_card,
    style_graph,
)

PAGE_NAME = "busiest_weeks"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

SLIDER_ID = f"{PAGE_NAME}_slider"
SHOW_BY_ID = f"{PAGE_NAME}_show_by"
MAIN_GRAPH_ID = f"{PAGE_NAME}_main_graph"
CATEGORY_GRAPH_ID = f"{PAGE_NAME}_category_graph"
ROW_ID = f"{PAGE_NAME}_row"


def busiest_weeks_layout():
    card_page = create_card(
        "Watch Activity For Busiest Weeks During Selected Period and Their Compositions"
    )

    slider = create_slider(id=SLIDER_ID, min_value=5, max_value=20, value=10)

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False,
    )

    show_by_dropdown = create_dropdown(
        id=SHOW_BY_ID,
        text="Show By",
        options=["Category", "Video Type"],
        value="Category",
        size=4,
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    details = create_filter_details(
        row_list=[
            slider,
            dbc.Row([date_range, show_by_dropdown]),
        ]
    )
    graphs_combined = dbc.Row(
        [
            create_graph_card("Busiest weeks", MAIN_GRAPH_ID, 6),
            create_graph_card("Breakdown", CATEGORY_GRAPH_ID, 6),
        ],
        className="g-3",
    )

    return html.Div([
        card_page,
        html.Br(),
        details,
        html.Br(),
        dbc.Row(id=ROW_ID, className="mb-3 g-3"),
        html.Br(),
        graphs_combined,
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID),
    ])


@user_cache
def busiest_weeks_result(chosen, limit, start_date, end_date):
    return get_query().most_watched_week(
        category_or_type=chosen,
        limit=limit,
        lower_range=start_date,
        upper_range=end_date
    )


@user_cache
def build_busiest_weeks(limit, start_date, end_date, chosen):
    df_main, df_selected, df_total, df_avg = busiest_weeks_result(chosen, limit, start_date, end_date)
    df_main = df_main.copy()
    df_selected = df_selected.copy()

    figure_main = style_graph(create_stacked_bar_graph(
        df_main,
        chosen,
        x_axis="Week",
        y_axis="Sub Count",
        hover="Total Count",
        generic=False,
    ), height=400)

    figure_selected = style_graph(create_horizontal_bar_graph(
        df_selected,
        x="Sub Count",
        y="Video Type" if "Video Type" in df_selected.columns else "Category",
    ), height=400)

    stats = [
        create_block(label="Total Number of Videos", value=df_total, size=6),
        create_block(label="Average Number of Videos Across", value=df_avg, size=6),
    ]

    return (
        figure_main,
        figure_selected,
        [dbc.AccordionItem(create_table(table_df=df_main), title="Show Table")],
        stats,
    )


@callback(
    Output(MAIN_GRAPH_ID, "figure"),
    Output(CATEGORY_GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Output(ROW_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(SHOW_BY_ID, "value"),
)
def update_graph(limit, start_date, end_date, chosen):
    return build_busiest_weeks(limit, start_date, end_date, chosen)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(SHOW_BY_ID, "value"),
    prevent_initial_call=True,
)
def download_busiest_weeks_csv(_, limit, start_date, end_date, chosen):
    df = busiest_weeks_result(chosen, limit, start_date, end_date)

    return dcc.send_data_frame(
        df[0].to_csv,
        f"busiest_weeks_{start_date}_to_{end_date}.csv",
        index=False,
    )
