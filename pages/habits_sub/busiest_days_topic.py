import dash_bootstrap_components as dbc

from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache

from visual import (
    create_stacked_bar_graph,
    create_accordion,
    create_card,
    create_date_range,
    create_button,
    create_dropdown,
    create_slider,
    create_filter_details,
    create_pie_graph,
    create_table,
    create_horizontal_bar_graph,
    create_block,
    create_graph_card,
    style_graph
)

PAGE_NAME = "busiest_days"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

WEEKDAY_DROPDOWN_ID = f"{PAGE_NAME}_weekday"
SLIDER_ID = f"{PAGE_NAME}_slider"
SHOW_BY_ID = f"{PAGE_NAME}_show_by"
MAIN_GRAPH_ID = f"{PAGE_NAME}_main_graph"
WEEKDAY_GRAPH_ID = f"{PAGE_NAME}_weekday_graph"
CATEGORY_GRAPH_ID = f"{PAGE_NAME}_category_graph"
WEEKDAY_COL_ID = f"{PAGE_NAME}_weekday_col"
CATEGORY_COL_ID = f"{PAGE_NAME}_category_col"
CATEGORY_TITLE_ID = f"{PAGE_NAME}_category_title"

ROW_ID = f"{PAGE_NAME}_row"


def busiest_days_layout():
    card_page = create_card(
        "Watch Activity For Busiest Days During Selected Period and Their Compositions"
    )

    slider = create_slider(id=SLIDER_ID, min_value=5, max_value=20, value=10)

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False
    )

    show_by_dropdown = create_dropdown(
        id=SHOW_BY_ID,
        text="Show By",
        options=["Category", "Video Type"],
        value="Category",
        size=4
    )

    weekday_dropdown = create_dropdown(
        id=WEEKDAY_DROPDOWN_ID,
        text="Weekday",
        options=["All", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        value="All",
        size=4
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    details = create_filter_details(
        row_list=[
            slider,
            dbc.Row([date_range, show_by_dropdown, weekday_dropdown])
        ]
    )

    graphs = \
        [
            create_graph_card("Busiest days", MAIN_GRAPH_ID, 12),
            create_graph_card("By weekday", WEEKDAY_GRAPH_ID, 5, col_id=WEEKDAY_COL_ID),
            create_graph_card("By category", CATEGORY_GRAPH_ID, 7,
                       col_id=CATEGORY_COL_ID, title_id=CATEGORY_TITLE_ID),
        ]

    return html.Div([
        card_page,
        html.Br(),
        details,
        html.Br(),
        dbc.Row(id=ROW_ID, className="mb-3 g-3"),
        dbc.Row(graphs, className="g-3 mb-4"),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])


@user_cache
def busiest_days_result(chosen, limit, start_date, end_date, weekday):
    return get_query().the_busiest_day(
        category_or_type=chosen,
        limit=limit,
        lower_range=start_date,
        upper_range=end_date,
        weekday=weekday
    )


@user_cache
def build_busiest_days(limit, start_date, end_date, chosen, weekday):
    weekday = None if weekday == "All" else weekday

    df_main, df_weekday, df_selected, df_total, df_avg = busiest_days_result(chosen, limit, start_date, end_date, weekday)
    df_main = df_main.copy()
    df_weekday = df_weekday.copy()
    df_selected = df_selected.copy()

    figure_main = style_graph(create_stacked_bar_graph(
        df_main,
        chosen,
        x_axis="Date",
        y_axis="Sub Count",
        hover=["Total Count", "Day of Week"],
        generic=False
    ), height=380)

    figure_weekday = style_graph(create_pie_graph(
        graph_df=df_weekday,
        value_col="Total Count",
        name_col="Day of Week"
    ), height=340)
    figure_weekday.update_traces(hole=0.65, textinfo="percent")

    figure_selected = style_graph(create_horizontal_bar_graph(
        df_selected,
        x="Sub Count",
        y=("Video Type" if "Video Type" in df_selected.columns else "Category")
    ), height=340)

    stats = [
        create_block(label="Total Number of Videos", value=df_total, size=6),
        create_block(label="Average Number of Videos Across", value=df_avg, size=6)
    ]

    weekday_style = {"display": "none"} if weekday else {}
    category_width = 12 if weekday else 7

    return (
        figure_main,
        figure_weekday,
        figure_selected,
        [dbc.AccordionItem(create_table(table_df=df_main), title="Show Table")],
        stats,
        weekday_style,
        category_width,
        f"By {chosen.lower()}",
    )


@callback(
    Output(MAIN_GRAPH_ID, "figure"),
    Output(WEEKDAY_GRAPH_ID, "figure"),
    Output(CATEGORY_GRAPH_ID, "figure"),
    Output(ACCORDION_ID, "children"),
    Output(ROW_ID, "children"),
    Output(WEEKDAY_COL_ID, "style"),
    Output(CATEGORY_COL_ID, "lg"),
    Output(CATEGORY_TITLE_ID, "children"),
    Input(SLIDER_ID, "value"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(SHOW_BY_ID, "value"),
    Input(WEEKDAY_DROPDOWN_ID, "value")
)
def update_graph(limit, start_date, end_date, chosen, weekday):
    return build_busiest_days(limit, start_date, end_date, chosen, weekday)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(SLIDER_ID, "value"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(SHOW_BY_ID, "value"),
    State(WEEKDAY_DROPDOWN_ID, "value"),
    prevent_initial_call=True
)
def download_busiest_days_csv(_, limit, start_date, end_date, chosen, weekday):

    weekday = None if weekday == "All" else weekday

    df = busiest_days_result(chosen, limit, start_date, end_date, weekday)

    return dcc.send_data_frame(
        df[0].to_csv,
        f"busiest_days_{start_date}_to_{end_date}.csv",
        index=False
    )
