
import dash_bootstrap_components as dbc
from queries.query_connection import query
from dash import html, dcc, callback, Output, Input, State
from visual_functions import table, bump_graph

def interest_trend_layout():
    years = query.all_years()
    categories_size = query.distinct_categories()
    return html.Div([
        dbc.Card("Discover your Top Categories over time", body=True, className="mt-2"),
        html.Br(),
        dcc.Slider(3, categories_size, 1, value=categories_size//2, id='slider_interest_trend'),
        html.Br(),
        dbc.Row([
            dbc.Col([
                html.H6("Year:", className="content"),
                dcc.Dropdown(id='dropdown_year_interest_trend',
                        options=["All"] + years,
                        value=max(years), clearable=False
                    ),
            ], md=3),
            dbc.Col([
                html.H6("Video Type:", className="content"),
                dcc.Dropdown(id='dropdown_type_interest_trend',
                        options=['All', 'Video', 'Reel', 'Unavailable'],
                        value='All', clearable=False
                ),
            ], md=3),
        ]),
        html.Br(),
        dcc.Graph(id='interest_trend_graph'),
        html.Br(),
        dbc.Row([
            dbc.Col(html.Button("Download CSV", id="download_interest_trend_btn"), md=2, className="ms-auto text-end"),
        ]),
        dbc.Accordion(id='interest_trend_table', start_collapsed=True, flush=True),
        dcc.Download(id="download_interest_trend"),
    ])

@callback(
    Output("interest_trend_graph", "figure"),
    Output("interest_trend_table", "children"),
    Input('dropdown_type_interest_trend', "value"),
    Input('dropdown_year_interest_trend', "value"),
    Input('slider_interest_trend', "value")
)
def update_graph(video_type, year, limit):
    video_type = None if video_type == 'All' else video_type.lower()
    year = None if year == 'All' else year

    df, interest_top =query.interest_trend(limit, year, video_type)
    x_value = "Month" if year else "Year"
    figure = bump_graph(df=df, x=x_value, entity="Video Category", rank="Rank", top_n=limit, highlight=interest_top)
    return figure, [dbc.AccordionItem(table(df), title="Show data")]

@callback(
    Output("download_interest_trend", "data"),
    Input("download_interest_trend_btn", "n_clicks"),
    State('slider_interest_trend', "value"),
    State('dropdown_type_interest_trend', "value"),
    State('dropdown_year_interest_trend', "value"),
    prevent_initial_call=True
)
def download_channel_trend_csv(_, limit, video_type, year):
    video_type = None if video_type == 'All' else video_type.lower()
    year = None if year == 'All' else year

    result =query.interest_trend(limit, year, video_type)

    return dcc.send_data_frame(result[0].to_csv, f"category_trend_{year}.csv", index=False)