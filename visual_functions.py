
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import dash_table
import dash_mantine_components as dmc
import dash_bootstrap_components as dbc
from plotly.subplots import make_subplots
import networkx as nx
from dash import html
import numpy as np
import math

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

def pie_graph(graph_df, value_col, name_col):
    figure = px.pie(graph_df, values=value_col, names=name_col, hole=.3)
    if graph_df.empty:
        figure = figure.add_annotation(text="No data for the selected filters", showarrow=False)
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

def exp(score_board, n_labels=25):
    PALETTE = px.colors.qualitative.Plotly + px.colors.qualitative.Set2
    EDGE_WIDTHS = [0.5, 1.0, 2.0, 3.5]

    G = nx.Graph()
    for (a, b), w in score_board.items():
        if G.has_edge(a, b):
            G[a][b]["weight"] += w
        else:
            G.add_edge(a, b, weight=w)
    G.remove_nodes_from(list(nx.isolates(G)))

    comms = sorted(nx.community.louvain_communities(G, weight="weight", seed=42),
                   key=len, reverse=True)
    strength = dict(G.degree(weight="weight"))
    max_s = max(strength.values())

    fig = go.Figure()
    trace_owner = []   # cluster index for every trace, used to build visibility masks
    menu_labels = []

    for ci, comm in enumerate(comms):
        color = PALETTE[ci % len(PALETTE)]
        H = G.subgraph(comm)
        pos = nx.spring_layout(H, weight="weight", seed=42)  # layout per cluster
        ranked = sorted(comm, key=strength.get, reverse=True)
        labelled = set(ranked[:n_labels])

        # --- edges, bucketed by weight ---
        buckets = [([], []) for _ in EDGE_WIDTHS]
        max_w = max((d["weight"] for *_, d in H.edges(data=True)), default=1)
        for a, b, d in H.edges(data=True):
            i = min(len(EDGE_WIDTHS) - 1,
                    int(len(EDGE_WIDTHS) * math.sqrt(d["weight"] / max_w)))
            xs, ys = buckets[i]
            xs += [pos[a][0], pos[b][0], None]
            ys += [pos[a][1], pos[b][1], None]
        for width, (xs, ys) in zip(EDGE_WIDTHS, buckets):
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode="lines", hoverinfo="skip", showlegend=False,
                line=dict(width=width, color="rgba(120,120,120,0.3)"),
                visible=(ci == 0)))
            trace_owner.append(ci)

        # --- nodes ---
        nodes = list(H.nodes())
        fig.add_trace(go.Scatter(
            x=[pos[n][0] for n in nodes],
            y=[pos[n][1] for n in nodes],
            mode="markers+text",
            text=[str(n) if n in labelled else "" for n in nodes],
            textposition="top center",
            hovertext=[f"{n}<br>strength: {strength[n]:.1f}" for n in nodes],
            hoverinfo="text",
            marker=dict(color=color,
                        size=[8 + 22 * math.sqrt(strength[n] / max_s) for n in nodes],
                        line=dict(width=1, color="white")),
            showlegend=False,
            visible=(ci == 0)))
        trace_owner.append(ci)

        top = ", ".join(str(n) for n in ranked[:2])
        menu_labels.append(f"Cluster {ci + 1} · {len(comm)} nodes · {top}")

    # --- dropdown ---
    buttons = []
    for ci, label in enumerate(menu_labels):
        buttons.append(dict(
            label=label,
            method="update",
            args=[{"visible": [owner == ci for owner in trace_owner]},
                  {"title": label}],
        ))

    fig.update_layout(
        title=menu_labels[0],
        updatemenus=[dict(buttons=buttons, direction="down", x=0.0, y=1.12,
                          xanchor="left", yanchor="top", showactive=True)],
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x"),
        plot_bgcolor="white",
        height=700,
        margin=dict(t=100),
    )
    return fig

def filter_data(table_df, search):
    return table_df[table_df.astype(str).apply(lambda c: c.str.contains(search, case=False, regex=False)).any(axis=1)]

