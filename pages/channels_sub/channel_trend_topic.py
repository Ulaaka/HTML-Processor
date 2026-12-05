
import dash_bootstrap_components as dbc
from queries.query_connection import query
from dash import html, dcc, callback, Output, Input, State
from visual_functions import table, bump_graph
from html_parser import category_mapping

def channel_trend_layout():
    years = query.all_years()

    return html.Div([
        dbc.Card("Watch Activity Heatmap For Selected Month", body=True, className="mt-2"),
        html.Br(),
        dcc.Slider(5, 40, 5, value=20, id='slider_channel_trend'),
        html.Br(),
        dbc.Row([
            dbc.Col([
                html.H6("Year:", className="content"),
                dcc.Dropdown(id='dropdown_year_channel_trend',
                        options=["All"] + years,
                        value=max(years), clearable=False
                    ),
            ], md=3),
            dbc.Col([
                html.H6("Category:", className="content"),
                dcc.Dropdown(id='dropdown_category_channel_trend',
                        options=['All'] + list(category_mapping.values()),
                        value='All', clearable=False
                ),
            ], md=3),
            dbc.Col([
                html.H6("Video Type:", className="content"),
                dcc.Dropdown(id='dropdown_type_channel_trend',
                        options=['All', 'Video', 'Reel', 'Unavailable'],
                        value='All', clearable=False
                ),
            ], md=3),
        ]),
        html.Br(),
        dcc.Graph(id='channel_trend_graph'),
        html.Br(),
        dbc.Row([
            dbc.Col(html.Button("Download CSV", id="download_channel_trend_btn"), md=2, className="ms-auto text-end"),
        ]),
        dbc.Accordion(id='channel_trend_table', start_collapsed=True, flush=True),
        dcc.Download(id="download_channel_trend"),
    ])

@callback(
    Output("channel_trend_graph", "figure"),
    Output("channel_trend_table", "children"),
    Input('dropdown_category_channel_trend', "value"),
    Input('dropdown_type_channel_trend', "value"),
    Input('dropdown_year_channel_trend', "value"),
    Input('slider_channel_trend', "value")
)
def update_graph(video_category, video_type, year, limit):
    video_category = None if video_category == 'All' else video_category
    video_type = None if video_type == 'All' else video_type.lower()
    year = None if year == 'All' else year

    df, channels_top =query.channel_trend(limit=limit, year=year, video_category=video_category, video_type=video_type)
    x_value = "Month" if year else "Year"
    figure = bump_graph(df=df, x=x_value, entity="Channel Name", rank="Rank", top_n=limit, highlight=channels_top)

    return figure, [dbc.AccordionItem(table(df, url="Channel URL"), title="Show data")]

@callback(
    Output("download_channel_trend", "data"),
    Input("download_channel_trend_btn", "n_clicks"),
    State('slider_channel_trend', "value"),
    State('dropdown_category_channel_trend', "value"),
    State('dropdown_type_channel_trend', "value"),
    State('dropdown_year_channel_trend', "value"),
    prevent_initial_call=True
)
def download_channel_trend_csv(_, limit, video_category, video_type, year):
    video_category = None if video_category == 'All' else video_category
    video_type = None if video_type == 'All' else video_type.lower()
    year = None if year == 'All' else year

    result =query.channel_trend(limit=limit, year=year, video_category=video_category, video_type=video_type)

    return dcc.send_data_frame(result[0].to_csv, f"channel_trend_{year}.csv", index=False)