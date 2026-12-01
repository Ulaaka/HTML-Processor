
import plotly.express as px
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import dash_table
import dash_mantine_components as dmc
import dash_bootstrap_components as dbc

from dash import html
import numpy as np
# ---- Table ----
TABLE_STYLE = dict(
    page_size=10, 
    sort_action="native", 
    style_table={"overflowX": "auto"},
    style_header={"backgroundColor": "#f8f9fa", "fontWeight": "600", "border": "none",
                  "borderBottom": "1px solid #dee2e6"},
    style_cell={"border": "none", "borderBottom": "1px solid #f1f3f5", "padding": "8px 12px",
                "textAlign": "left", "fontFamily": "inherit", "fontSize": "0.9rem",
                "maxWidth": 320, "overflow": "hidden", "textOverflow": "ellipsis"},
)

TIMELINE_CENTRE = {
    "position": "absolute", "left": "50%", "top": 0, "bottom": 0,
    "width": "2px", "background": "#dee2e6", "transform": "translateX(-50%)",
    }

def timeline_format(iteration):
    on_left = iteration % 2 == 0
    edge = "right" if on_left else "left"

    return {
        'dot' : {
            "position": "absolute", "top": "4px", edge: "-7px", "zIndex": 1,
            "width": "14px", "height": "14px", "borderRadius": "50%",
            "background": "#0d6efd", "border": "2px solid white"
        },
        'items' : {
            "position": "relative", "width": "50%",
            "marginLeft": "0" if on_left else "50%",
            "padding": "0 28px 24px 0" if on_left else "0 0 24px 28px",
            "textAlign": edge
        },
        'position' : {"position": "relative"}
        }


def block(value, label):
    return dbc.Col(dbc.Card(dbc.CardBody([
        html.H4(value, className="mb-0 text-truncate"),
        html.Small(label, className="text-muted"),
    ])), md=4)

def timeline_videos_old(df, main, main_url, badge, timestamp, side, side_url):
    dict =  df.to_dict("records")
    items = [
        dmc.TimelineItem(
            title=html.Div([html.A(r[main], href=r[main_url], target="_blank", rel="noreferrer"), " ", dbc.Badge(r[badge], color="secondary")]),
            children=[
                html.Div(f"{r[timestamp]:{"%H:%M:%S"}}"),
                html.Div(html.A(r[side], href=r[side_url], target="_blank", rel="noreferrer")),
            ],
        )
        for r in dict
    ]
    return dmc.Timeline(children=items, bulletSize=14, lineWidth=2)

def timeline_videos(df, main, main_url, badge, timestamp, side, side_url):
    centre_line = html.Div(style=TIMELINE_CENTRE)
    dict = df.to_dict("records")

    items = []
    for i, r in enumerate(dict):
        result = timeline_format(i)

        dot = html.Div(style=result['dot'])
        content = html.Div([
            html.Div([html.A(r[main], href=r[main_url], target="_blank", rel="noreferrer"), " ", dbc.Badge(r[badge], color="secondary")]),
            html.Div(f"{r[timestamp]:{"%H:%M:%S"}}"),
            html.Div(html.A(r[side], href=r[side_url], target="_blank", rel="noreferrer")),
        ])
        items.append(html.Div([dot, content], style=result['items']))

    return html.Div([centre_line, *items], style=result['position'])

def timeline_channel(df, channel_name, channel_url, badge, total_watch, year_month):
    centre_line = html.Div(style=TIMELINE_CENTRE)
    dict = df.to_dict("records")

    items = []
    for i, r in enumerate(dict):
        result = timeline_format(i)

        dot = html.Div(style=result['dot'])
        content = html.Div([
            html.Div([html.A(r[channel_name], href=r[channel_url], target="_blank", rel="noreferrer"),
                      " ", dbc.Badge(r[badge], color="secondary")]),
            html.Div(f"Total Watch: {r[total_watch]}"),
            html.Div(html.Strong(r[year_month])),
        ])
        items.append(html.Div([dot, content], style=result['items']))

    return html.Div([centre_line, *items], style=result['position'])

def timestamp_formatter(mins):
    if mins < 60:
        return f"{mins} mins"
    else:
        hours = mins // 60
        remain = mins - (hours * 60)
        return f"{hours} H {remain} M"


def table(table_df, url=None, accordion = True, search = None):
    table_df = table_df.copy()

    if url is None:
        url = []

    if not isinstance(url, (list, tuple, set)):
        url = [url]

    if search:
        table_df = filter_data(table_df, search)

    for c in table_df.columns:
        if pd.api.types.is_datetime64_any_dtype(table_df[c]):
            table_df[c] = table_df[c].dt.strftime("%Y-%m-%d %H:%M")

    for i in url:
                table_df[i] = table_df[i].map(lambda u: f"[open]({u})")

    cols = [{"name": str(c), "id": str(c), **({"presentation": "markdown"} if c in url else {})} for c in table_df.columns]

    if accordion:
        return dash_table.DataTable(data=table_df.to_dict("records"), columns=cols, **TABLE_STYLE)
    else:
        return table_df.to_dict("records"), cols

# --------  Graphs -------

def hbar(df, x, y, n=20, **kw):
    d = df.head(n).assign(_label=lambda t: t[y].map(short))
    fig = px.bar(d, x=x, y="_label", orientation="h", hover_name=y, **kw)
    fig.update_yaxes(autorange="reversed", title=None)
    return fig

def short(s, n=45):
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "…"

def generic_bar(graph_df, x_axis, y_axis, chosen):
    figure = px.bar(graph_df, x=x_axis, y=y_axis, color=chosen, barmode="group")
    return figure

def clock(df):
    s = df.set_index("hour")["Total Count"].reindex(range(24), fill_value=0)
    fig = go.Figure(go.Barpolar(r=s.values, theta=[h * 15 + 7.5 for h in s.index], width=15,
                                hovertext=[f"{h}:00" for h in s.index], hoverinfo="text+r"))
    fig.update_layout(polar=dict(
        angularaxis=dict(direction="clockwise", rotation=90, tickvals=list(range(0, 360, 45)),
                         ticktext=[f"{h}:00" for h in range(0, 24, 3)]),
        radialaxis=dict(showticklabels=False, gridcolor="#e9ecef")))
    return fig

def bar_graph(graph_df, chosen, x_axis, y_axis, hover, title = None):
    title = "" if title is None else title

    if not isinstance(hover, list):
        hover = [hover]


    figure = px.bar(
        graph_df,
        x=x_axis,
        y=y_axis,
        color=chosen,
        title=title,
        barmode='stack',
        hover_data=hover,
    )
    figure.update_xaxes(type='category')

    return figure

def line_graph(graph_df, chosen, title=None):
    title = "" if title is None else title

    figure = px.line(
        graph_df,
        markers=True,
        title=title,
        labels={"Hour": "Hour", "value": "Count", "variable": chosen},
    )

    figure.update_layout(
        xaxis=dict(tickmode="linear", dtick=1),
        template="plotly_white",
        legend_title_text=chosen,
    )

    return figure

def pie_graph(graph_df, value_col, name_col):
    figure = px.pie(graph_df, values=value_col, names=name_col, hole=.3)
    if graph_df.empty:
        figure = figure.add_annotation(text="No data for the selected filters", showarrow=False)
    return figure

def heatmap_graph(graph_df, x_label = "Week Number", y_label = "Week Day"):
    figure = px.imshow(
        graph_df,
        labels=dict(x=x_label, y=y_label, color_continuous_scale="Greens")
    )

    return figure


def streaks_graph(graph_df, x_start, x_end, y_axis, chosen):
   figure = px.timeline(graph_df, x_start=x_start, x_end=x_end, y=y_axis, color=chosen, color_continuous_scale="Blues")\
                    .update_yaxes(autorange="reversed", title=None)

   return figure


def scatter_graph(graph_df, x_axis, y_axis, size_value, hover_value=None):
    figure = px.scatter(graph_df, x=x_axis, y=y_axis, size=size_value, hover_name=hover_value, size_max=40)
    return figure

# sourced from https://plotly.com/blog/dot-plot-guide/
def dot_plot(df, label, series, names=None, sort_by=None, log=False):
    names = names or series
    colors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
    d = df.sort_values(sort_by or series[0])
    fig = go.Figure([
        go.Scatter(x=d[col], y=d[label], mode="markers", name=name,
                   marker=dict(size=11, color=color, line=dict(width=1, color="white")))
        for col, name, color in zip(series, names, colors)
    ])
    fig.update_layout(
        template="simple_white",
        legend=dict(orientation="h", y=1.02, yanchor="bottom"),
        yaxis=dict(categoryorder="array", categoryarray=list(d[label]), ticks="",
                   showline=False, showgrid=True, gridcolor="#c3c2bc", griddash="dot"),
        xaxis=dict(type="log" if log else "linear", showgrid=True, zeroline=False),
    )
    return fig

# sourced from https://plotly.com/python/treemaps/
def tree_map(df, constant, layer_list, value, color, hover_value = None):
    fig = px.treemap(df, path=[px.Constant(constant), *layer_list], values=value,
                    color=color, hover_data=hover_value if hover_value else [],
                    color_continuous_scale='RdBu',
                    color_continuous_midpoint=np.average(df[color], weights=df[value]))
    fig.update_layout(margin = dict(t=50, l=25, r=25, b=25))
    return fig

def filter_data(table_df, search):
    return table_df[table_df.astype(str).apply(lambda c: c.str.contains(search, case=False, regex=False)).any(axis=1)]

