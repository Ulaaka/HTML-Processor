
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import dash_table, dcc
import dash_mantine_components as dmc
import dash_bootstrap_components as dbc
from plotly.subplots import make_subplots
from dash import html
import numpy as np
import math
import textwrap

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

COLORS = {
    "page": "#18191a",
    "card": "#242526",
    "surface": "#303338",
    "text": "#e4e6eb",
    "muted": "#b0b3b8",
    "border": "#3e4042",
    "blue": "#4599ff",
    "teal": "#45bd86",
    "amber": "#e5b45b",
    "purple": "#a78bfa",
}

PALETTE = [
    COLORS["blue"],
    COLORS["teal"],
    COLORS["amber"],
    COLORS["purple"],
    "#f071a5",
    "#56c5d0",
]

TIMELINE_CENTRE = {
    "position": "absolute", "left": "50%", "top": 0, "bottom": 0,
    "width": "2px", "background": "#dee2e6", "transform": "translateX(-50%)",
    }

NETWORKS_STYLE = {
    "palette" : px.colors.qualitative.Plotly + px.colors.qualitative.Set2,
    "edge_widths" : [0.5, 1.0, 2.0, 3.5]

}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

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

def block(value, label, size=4):
    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H4(value, className="mb-0 text-truncate"),
                html.Small(label, className="text-muted"),
            ]),
            className="h-100"
        ),
        md=size
    )
# create functions for widgets
def create_download_button(id, label = "Download CSV ⤓", md = 2, col_class = "ms-auto text-end"):
    return dbc.Row([
            dbc.Col(dbc.Button(label, id=id), md=md, className=col_class)
            ])
def create_accordion(id):
    return dbc.Accordion(id=id, start_collapsed=True, flush=True)

def create_scroll_area(id, height = 500):
    return dmc.ScrollArea(html.Div(id=id),h=height,type="auto")

def create_date_range(id, first_day, last_day, name = "Date Range", size = 4, as_row=True):
     col = dbc.Col([
                dbc.Label(name, className="fw-bold text-dark"),
                dcc.DatePickerRange(
                    id=id,
                    min_date_allowed=first_day,
                    max_date_allowed=last_day,
                    initial_visible_month=first_day,
                    end_date=last_day
                ),
            ], md=size)

     if  as_row:
         return dbc.Row([col])

     return col

def create_card(name):
    return dbc.Card(name, body=True, className="mt-2")

def create_slider(id, min_value, max_value, value, increment = 1, is_range=False):
    if is_range:
        return dcc.RangeSlider(min_value, max_value, increment, value=value, id=id)

    return dcc.Slider(min_value, max_value, increment, value=value, id=id)

def create_dropdown(id, text, options=None, value=None, size = 3, as_row = False):

    dropdown = dcc.Dropdown(id=id, options=options, value=value, clearable=False) if options else dcc.Dropdown(id=id)

    col = dbc.Col([dbc.Label(text, className="fw-bold text-dark"),dropdown], md=size
)

    if as_row:
        return dbc.Row([col])
    return  col

def create_single_day_pick(id, min, max, name , size = 4):
    return dbc.Col([
        dbc.Label(name, className="fw-bold text-dark"),
        dcc.DatePickerSingle(
            id=id,
            min_date_allowed=min,
            max_date_allowed=max,
            initial_visible_month=max,
            date=max
        ),
    ], md=size)

def create_number_input(id, name, value, size = 4):

    return dbc.Col([
        dbc.Label(name, className="fw-bold text-dark"),
        dcc.Input(id=id, value=value, type="number", min=1),
    ], md=size)


def create_row_3(id):
    return dbc.Row(id=id, className="mb-3 g-3")

def create_details(row_list, name="Filters", open=True):
    """
    Each item of row_list represents a filter row.
    """

    return html.Details(
        className="filter-panel",
        open=open,
        children=[
            html.Summary(
                className="filter-panel__title",
                children=[
                    html.Div([
                        html.Span("⚙", className="filter-panel__icon"),
                        html.Span(name, className="filter-panel__name")
                    ], className="filter-panel__heading")
                ]
            ),

            html.Div(
                className="filter-panel__body",
                children=[
                    html.Div(
                        row,
                        className="filter-row"
                    )
                    for row in row_list
                ]
            )
        ]
    )

def create_filter_panel(row_list):
    """
    Each item of row_list represents a filter row.
    """

    return html.Div(
        className="filter-panel",
        children=[
            html.Div(
                className="filter-panel__body",
                children=[
                    html.Div(
                        row,
                        className="filter-row"
                    )
                    for row in row_list
                ]
            )
        ]
    )
def create_range(name, min_id, max_id, value_list, size = 6):
    return dbc.Col([
            dbc.Label(name, className="fw-bold text-dark"),
            dbc.Row([
                dbc.Col(
                    dbc.Input(
                        id=min_id,
                        type="number",
                        min=value_list[0],
                        max=value_list[1],
                        step=1,
                        value=value_list[0],
                        placeholder="Min"
                    )
                ),
                dbc.Col(
                    dbc.Input(
                        id=max_id,
                        type="number",
                        min=value_list[0],
                        max=value_list[1],
                        step=1,
                        value=value_list[1],
                        placeholder="Max"
                    )
                )
            ], className="g-2")
        ], md=size)

def intersperse(lst, item):
    result = [item] * (len(lst) * 2 - 1)
    result[0::2] = lst
    return result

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


def hbar(df, x, y, **kw):
    d = df.assign(_label=[f"#{i + 1}" for i in pd.factorize(df[y])[0]])
    fig = px.bar(d, x=x, y="_label", orientation="h", hover_name=y, **kw)
    fig.update_yaxes(autorange="reversed", title=None, tickfont_size=10)

    fig.update_xaxes(domain=[0, 0.45])
    rows = d.drop_duplicates("_label")
    for label, title in zip(rows["_label"], rows[y]):
        fig.add_annotation(
            x=0.48, xref="paper", xanchor="left",
            y=label, yref="y",
            text=textwrap.shorten(str(title), width=70, placeholder=" …"),
            font_size=10, showarrow=False,
        )

    fig.update_layout(
        bargap=0.3,
        height=20 * len(rows) + 100,
        margin=dict(t=60, b=40, l=40, r=10),
        legend=dict(orientation="h", y=1.02, yanchor="bottom"),
    )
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

def bar_graph(graph_df, chosen, x_axis, y_axis, hover, generic = True, title = None):
    title = "" if title is None else title

    if not isinstance(hover, list):
        hover = [hover]

    order = x_axis if generic else y_axis

    figure = px.bar(
        graph_df,
        x=x_axis,
        y=y_axis,
        color=chosen,
        title=title,
        barmode='stack',
        hover_data=hover,
        category_orders={x_axis: sorted(graph_df[order].unique())}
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

def pie_graph(graph_df, value_col, name_col, title=None):
    figure = px.pie(graph_df, values=value_col, names=name_col, hole=0.3, title=title)
    if graph_df.empty:
        figure = figure.add_annotation(
            text="No data for the selected filters",
            showarrow=False,
        )
    return figure

def streaks_graph(graph_df, x_start, x_end, y_axis, chosen):
   figure = px.timeline(graph_df, x_start=x_start, x_end=x_end, y=y_axis, color=chosen, color_continuous_scale="Blues")\
                    .update_yaxes(autorange="reversed", title=None)

   return figure


def scatter_graph(graph_df, x_axis, y_axis, size_value, hover_value=None):
    figure = px.scatter(graph_df, x=x_axis, y=y_axis, size=size_value, hover_name=hover_value, size_max=40)
    return figure

def scatter_length_distribution(graph_df, x_axis = "video_length", y_axis = "count"):

    thresholds = [0, 1, 2, 5, 10, 20, 30, 60, 100, 200, 300, 600, 1200]

    graph_df["video_length_log"] = np.log1p(graph_df[x_axis])
    graph_df["bubble_size"] = np.sqrt(graph_df[y_axis])

    figure = px.scatter(graph_df, x="video_length_log", y=y_axis, size="bubble_size")

    upper_bound = graph_df[x_axis].max() if len(graph_df) > 0 else 0
    tick_mins = [m for m in thresholds if m <= upper_bound * 1.1]

    figure.update_xaxes(
        tickmode="array",
        tickvals=np.log1p(tick_mins),
        ticktext=[f"{m} m" for m in tick_mins],
        title_text="Video Length in mins"
    )

    figure.update_traces(
        customdata=np.column_stack([graph_df[x_axis], graph_df[y_axis]]),
        hovertemplate=(
            "<b>Video Length:</b> %{customdata[0]:.1f} min<br>"
            "<b>Count:</b> %{customdata[1]:,}<extra></extra>"
        )
    )
    return figure

def dot_plot(df, label, series, names=None, sort_by=None, log=False):
    """
    sourced from https://plotly.com/blog/dot-plot-guide/
    """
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


def tree_map(df, constant, layer_list, value, color, hover_value = None):
    """
    sourced from https://plotly.com/python/treemaps/
    """
    fig = px.treemap(df, path=[px.Constant(constant), *layer_list], values=value,
                    color=color, hover_data=hover_value if hover_value else [],
                    color_continuous_scale='RdBu',
                    color_continuous_midpoint=np.average(df[color], weights=df[value]))
    fig.update_layout(margin = dict(t=50, l=25, r=25, b=25))
    return fig



def week_and_day(d):
    """Column (weeks since the Monday on or before Jan 1) and row (0 = Monday)."""
    jan1 = pd.Timestamp(d.year, 1, 1)
    return (d - jan1 + pd.Timedelta(days=jan1.weekday())).days // 7, d.weekday()


def make_calendar_heatmap(df, date, value, colorscale="Blues", zmid=None):
    """
    sourced from: https://plotly.com/blog/calendar-heatmap-guide/
    """

    VERTICAL_SPACE_DEFAULT = 0.04
    HEIGHT_DEFAULT = 180

    s = df.set_index(pd.to_datetime(df[date]))[value]
    years = sorted(s.index.year.unique())

    fig = make_subplots(
        rows=len(years),
        cols=1,
        vertical_spacing=min(VERTICAL_SPACE_DEFAULT, 0.15 / len(years))
    )

    for i, year in enumerate(years, start=1):
        days = pd.date_range(f"{year}-01-01", f"{year}-12-31")
        x, y = np.array([week_and_day(d) for d in days]).T

        fig.add_trace(go.Heatmap(
            x=x, y=y, z=np.zeros(len(days)),
            colorscale=[[0, "#e3e2dc"], [1, "#e3e2dc"]],
            showscale=False, xgap=2, ygap=2, hoverinfo="skip"
        ), i, 1)

        fig.add_trace(go.Heatmap(
            x=x, y=y, z=s.reindex(days),
            coloraxis="coloraxis", xgap=2, ygap=2,
            customdata=days.strftime("%b %d, %Y"),
            hoverongaps=False,
            hovertemplate="%{customdata}: %{z}<extra></extra>"
        ), i, 1)

        fig.update_xaxes(
            tickvals=[week_and_day(pd.Timestamp(year, m, 15))[0]
                      for m in range(1, 13)],
            ticktext=MONTHS,
            side="top",
            showgrid=False,
            zeroline=False,
            row=i, col=1
        )

        fig.update_yaxes(
            tickvals=[0, 2, 4, 6],
            ticktext=["Mon", "Wed", "Fri", "Sun"],
            autorange="reversed",
            title_text=str(year),
            showgrid=False,
            zeroline=False,
            row=i, col=1
        )

    fig.update_layout(
        coloraxis=dict(colorscale=colorscale, cmid=zmid),
        plot_bgcolor="white",
        height=max(HEIGHT_DEFAULT, 145 * len(years) + 50),
        autosize=True,
        margin=dict(l=55, r=20, t=40, b=20)
    )

    return fig

def heatmap_graph(graph_df, x_label = "Week Number", y_label = "Week Day"):
    """
    Heatmap that can be used for year and month selection
    """
    figure = px.imshow(
        graph_df,
        labels=dict(x=x_label, y=y_label, color_continuous_scale="Greens")
    )
    return figure

def pareto_chart(df, x_axis, y_axis_bar, y_axis_line):
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df[x_axis],
            y=df[y_axis_bar],
            name=y_axis_bar,
            yaxis="y1",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df[x_axis],
            y=df[y_axis_line],
            name="Cumulative %",
            mode="lines+markers",
            yaxis="y2",
        )
    )

    fig.update_layout(
        xaxis=dict(title=x_axis),
        yaxis=dict(title=y_axis_bar, rangemode="tozero"),
        yaxis2=dict(
            title="Cumulative %",
            overlaying="y",
            side="right",
            range=[0, 105],
        ),
        hovermode="x unified",
        margin = dict(t=25, l=50, r=50, b=25)

    )

    return fig

def bump_graph(df, x, entity, rank, top_n=10, highlight=(), spline=True):
    """
    sourced from: https://plotly.com/blog/bump-chart-guide/?utm_source=chatgpt.com
    """
    palette = [
        "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#6250d6",
        "#e0316b", "#0097a7", "#8d6e63", "#3949ab", "#c0ca33",
    ]
    unique_highlight = list(dict.fromkeys(highlight))
    colors = {e: palette[i % len(palette)] for i, e in enumerate(unique_highlight)}
    present = set(df[x].dropna())
    if isinstance(df[x].dtype, pd.CategoricalDtype):
        xs = [v for v in df[x].cat.categories if v in present]
    else:
        xs = sorted(present)
    df = df.assign(**{x: df[x].astype(object)})
    shown = df.loc[df[rank] <= top_n, entity].unique()
    fig = go.Figure()
    for e in sorted(shown, key=lambda e: e in colors):
        r = df[df[entity] == e].set_index(x)[rank].reindex(xs)
        r = r.where(r <= top_n)
        c = colors.get(e, "#c3c2bc")
        fig.add_trace(go.Scatter(
            x=xs, y=r, name=e, mode="lines+markers", connectgaps=False,
            line=dict(color=c, width=4 if e in colors else 2, shape="spline" if spline else "linear"),
            marker=dict(color=c, size=10 if e in colors else 6),
        ))
        for i, side, shift in ((0, "right", -10), (-1, "left", 10)):
            if pd.notna(r.iloc[i]):
                fig.add_annotation(x=xs[i], y=r.iloc[i], text=e, xanchor=side, xshift=shift,
                                   showarrow=False, font=dict(color=c if e in colors else "#52514e"))
    fig.update_yaxes(range=[top_n + 0.7, 0.7], visible=False)
    fig.update_xaxes(tickvals=xs, showgrid=False)
    fig.update_layout(showlegend=False, plot_bgcolor="white", margin=dict(l=40, r=40, t=40, b=40))
    return fig


def cluster_graph(G, comm, ci, strength, max_s, pos, n_labels=25):
    """
    Creates graphs for each cluster
    """

    palette = NETWORKS_STYLE["palette"]
    edge_widths = NETWORKS_STYLE["edge_widths"]
    color = palette[ci % len(palette)]
    H = G.subgraph(comm)
    ranked = sorted(comm, key=lambda n: strength.get(n, 0), reverse=True)
    labelled = set(ranked[:n_labels])

    fig = go.Figure()

    buckets = [([], []) for _ in edge_widths]
    max_w = max((d.get("weight", 1) for *_, d in H.edges(data=True)), default=1) or 1
    for a, b, d in H.edges(data=True):
        i = min(
            len(edge_widths) - 1,
            int(len(edge_widths) * math.sqrt(d.get("weight", 1) / max_w)),
        )
        xs, ys = buckets[i]
        xs += [pos[a][0], pos[b][0], None]
        ys += [pos[a][1], pos[b][1], None]

    for width, (xs, ys) in zip(edge_widths, buckets):
        if not xs:
            continue
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", hoverinfo="skip", showlegend=False,
            line=dict(width=width, color="rgba(120,120,120,0.3)"),
        ))

    nodes = list(H.nodes())
    s = {n: strength.get(n, 0) for n in nodes}
    fig.add_trace(go.Scatter(
        x=[pos[n][0] for n in nodes],
        y=[pos[n][1] for n in nodes],
        mode="markers+text",
        text=[str(n) if n in labelled else "" for n in nodes],
        textposition="top center",
        hovertext=[f"{n}<br>strength: {s[n]:.1f}" for n in nodes],
        hoverinfo="text",
        marker=dict(
            color=color,
            size=[8 + 22 * math.sqrt(s[n] / max_s) for n in nodes],
            line=dict(width=1, color="white"),
        ),
        showlegend=False,
    ))

    fig.update_layout(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False, scaleanchor="x"),
            plot_bgcolor="white",
            height=700,
            margin=dict(t=80),
        )
    return fig

def make_stat_card(role, entry, unit="Videos", dim_card=False, size=4):
    value, labels = entry

    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H4(
                    [value, html.Small(f" {unit}", className="text-muted")],
                    className="mb-0 text-truncate"
                ),
                html.Small(f"{role.upper()} Video Difference", className="text-muted"),

                html.Div(
                    [dbc.Badge(lbl, color="secondary", className="me-1") for lbl in labels],
                    className="mt-2"
                )
            ]),
            className="opacity-50" if dim_card else ""
        ),
        md=size
    )

def filter_data(table_df, search):
    return table_df[table_df.astype(str).apply(lambda c: c.str.contains(search, case=False, regex=False)).any(axis=1)]


def find_odd_sum(input):
    return sum(i for i in input if i % 2 != 0)