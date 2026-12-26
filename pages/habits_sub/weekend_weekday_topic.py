import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
from utils.helpers import create_id_name, get_query
from queries.duckdb.cache import user_cache
from visual import create_graph_card, style_graph

from visual import (
    create_accordion,
    create_card,
    create_date_range,
    create_button,
    create_dropdown,
    create_filter_panel,
    create_dot_graph,
    create_table,
    create_pie_graph,
    create_block,
    create_stats_card
)


PAGE_NAME = "weekend_weekday"
name_dict = create_id_name(page_name=PAGE_NAME)

DATE_RANGE_ID = name_dict["date_range"]
ACCORDION_ID = name_dict["accordion"]
DOWNLOAD_ID = name_dict["download"]
DOWNLOAD_BUTTON_ID = name_dict["download_button"]

FILTER_ID = f"{PAGE_NAME}_filter"
MAIN_GRAPH_ID = f"{PAGE_NAME}_graph_main"
COMPOSITION_GRAPH_ID = f"{PAGE_NAME}_graph_composition"
ROW_ID = f"{PAGE_NAME}_graph_row"


def weekend_weekday_layout():
    card_page = create_card("Comparison of Weekday and Weekend During Selected Period")

    date_range = create_date_range(
        id=DATE_RANGE_ID,
        first_day=get_query().first_day(),
        last_day=get_query().last_day(),
        as_row=False
    )

    filter_dropdown = create_dropdown(
        id=FILTER_ID,
        text="Filter By",
        options=["Category", "Type"],
        value="Category",
        size=4
    )

    download_button = create_button(id=DOWNLOAD_BUTTON_ID)
    accordion = create_accordion(id=ACCORDION_ID)
    filter_panel = create_filter_panel(row_list=[dbc.Row([date_range, filter_dropdown])])
    graphs_combined = \
        dbc.Row([
            create_graph_card("Weekday vs weekend", MAIN_GRAPH_ID, 7),
            create_graph_card("Composition of greater day type", COMPOSITION_GRAPH_ID, 5),
        ], className="g-3")

    return html.Div([
        card_page,
        html.Br(),
        filter_panel,
        html.Br(),
        dbc.Row(id=ROW_ID, className="mb-3 g-3"),
        html.Br(),
        graphs_combined,
        html.Br(),
        download_button,
        accordion,
        dcc.Download(id=DOWNLOAD_ID)
    ])


@user_cache
def weekend_weekday_result(category_or_type, start_date, end_date):
    return get_query().weekday_vs_weekend_alternative(
        category_or_type=category_or_type,
        lower_range=start_date,
        upper_range=end_date
    )


@user_cache
def build_weekend_weekday(start_date, end_date, category_or_type):
    df_main, df_comp, avg, max, min = weekend_weekday_result(category_or_type, start_date, end_date)
    df_main = df_main.copy()
    df_comp = df_comp.copy()

    figure_main = create_dot_graph(
        df=df_main,
        label=category_or_type,
        series=["Weekday Average", "Weekend Average"],
        names=["Weekday", "Weekend"],
        sort_by="Weekend Average",
        log=False
    )

    figure_comp = create_pie_graph(
        df_comp,
        value_col="count",
        name_col="sign",
        title="Composition of greater day type"
    )
    figure_main = style_graph(figure_main, height=450)
    figure_comp = style_graph(figure_comp, height=450)
    stats = [
        create_block(value=avg, label="AVERAGE Video Difference"),
        create_stats_card(role="max", entry=max),
        create_stats_card(role="min", entry=min)
    ]

    return figure_main, figure_comp, stats, [
        dbc.AccordionItem(create_table(table_df=df_main), title="Show Table")
    ]


@callback(
    Output(MAIN_GRAPH_ID, "figure"),
    Output(COMPOSITION_GRAPH_ID, "figure"),
    Output(ROW_ID, "children"),
    Output(ACCORDION_ID, "children"),
    Input(DATE_RANGE_ID, "start_date"),
    Input(DATE_RANGE_ID, "end_date"),
    Input(FILTER_ID, "value")
)
def update_graph(start_date, end_date, category_or_type):
    return build_weekend_weekday(start_date, end_date, category_or_type)


@callback(
    Output(DOWNLOAD_ID, "data"),
    Input(DOWNLOAD_BUTTON_ID, "n_clicks"),
    State(DATE_RANGE_ID, "start_date"),
    State(DATE_RANGE_ID, "end_date"),
    State(FILTER_ID, "value"),
    prevent_initial_call=True
)
def download_weekend_weekday_csv(_, start_date, end_date, category_or_type):
    result = weekend_weekday_result(category_or_type, start_date, end_date)

    df = result[0].melt(id_vars=category_or_type, var_name="Day type", value_name="Average")

    return dcc.send_data_frame(
        df.to_csv,
        f"weekend_weekday_{start_date}_to_{end_date}.csv",
        index=False
    )
