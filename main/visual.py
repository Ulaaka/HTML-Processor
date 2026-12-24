import math, textwrap
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import dash_mantine_components as dmc
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html, no_update
from plotly.subplots import make_subplots
from dash_iconify import DashIconify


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


DARK = False

if DARK:
    CHART_COLORS = [
        "#818CF8", "#22D3EE", "#FBBF24", "#34D399", "#FB7185",
        "#A78BFA", "#F472B6", "#2DD4BF", "#A3E635", "#FB923C",
    ]
else:
    CHART_COLORS = [
        "#4F7CF0", "#2FB394", "#E9A23B", "#8B6FE8", "#EC6A93",
        "#2BB5D0", "#8CC152", "#F0864F", "#7B879C", "#B5739D",
    ]
CHART_FONT = "Inter, -apple-system, Segoe UI, Roboto, sans-serif"
NEUTRAL_LINE = "rgba(100,116,139,0.35)"

CHART_THEME = dict(
    template="plotly_dark" if DARK else "plotly_white",
    text="#E4E6EB" if DARK else "#1F2937",
    muted="#9CA3AF" if DARK else "#6B7280",
    grid="rgba(255,255,255,0.08)" if DARK else "rgba(15,23,42,0.07)",
    surface="#242526" if DARK else "#FFFFFF",
    empty="#2E3136" if DARK else "#EEF1F5",
    neutral="#4B5563" if DARK else "#E5E7EB",
    hover_border="#3E4042" if DARK else "#E5E7EB",
)

SEQUENTIAL = (
    [[0, "#2F3354"], [1, "#818CF8"]] if DARK else [[0, "#CBD7FF"], [1, "#3B5BDB"]]
)


def polish(fig, grid="y", show_legend=True, legend_title="", **layout):
    """Shared look: transparent bg, quiet axes, soft grid, left-aligned title,
    horizontal legend on top, clean hover label.
    grid: "x", "y", "both" or None.  Extra kwargs go to update_layout."""
    t = CHART_THEME
    base = dict(
        template=t["template"],
        colorway=CHART_COLORS,
        font=dict(family=CHART_FONT, size=12, color=t["muted"]),
        title=dict(font=dict(size=15, color=t["text"]), x=0, xanchor="left"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=64, b=40, l=48, r=24),
        legend=dict(
            orientation="h", x=0, y=1.02, yanchor="bottom",
            title_text=legend_title, font=dict(size=11),
        ),
        hoverlabel=dict(
            bgcolor=t["surface"], bordercolor=t["hover_border"],
            font=dict(family=CHART_FONT, size=12, color=t["text"]),
        ),
    )
    if not show_legend:
        base["showlegend"] = False
    base.update(layout)
    fig.update_layout(**base)

    axis = dict(
        showline=False, zeroline=False, ticks="", gridcolor=t["grid"],
        tickfont=dict(size=11, color=t["muted"]), title_font_size=11,
    )
    fig.update_xaxes(showgrid=grid in ("x", "both"), **axis)
    fig.update_yaxes(showgrid=grid in ("y", "both"), **axis)
    fig.update_coloraxes(colorbar=dict(thickness=10, outlinewidth=0, tickfont=dict(size=10)))
    return fig


def hbar(df, x, y, **kw):
    t = CHART_THEME
    kw.setdefault("color_discrete_sequence", CHART_COLORS)
    d = df.assign(_label=[f"#{i + 1}" for i in pd.factorize(df[y])[0]])
    fig = px.bar(d, x=x, y="_label", orientation="h", hover_name=y, **kw)

    fig.update_traces(
        marker_cornerradius=0,
        marker_line_width=0,
        texttemplate="%{x:,.3~s}",
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=10, color=t["muted"]),
    )

    rows = d.drop_duplicates("_label")
    polish(
        fig, grid="x",
        bargap=0.3,
        height=26 * len(rows) + 110,
        margin=dict(t=60, b=40, l=40, r=20),
    )
    fig.update_yaxes(autorange="reversed", title=None, tickfont_size=10)
    fig.update_xaxes(domain=[0, 0.45], title=None, tickfont_size=10)

    for label, title in zip(rows["_label"], rows[y]):
        fig.add_annotation(
            x=0.48, xref="paper", xanchor="left",
            y=label, yref="y",
            text=textwrap.shorten(str(title), width=70, placeholder=" …"),
            font=dict(size=11, color=t["text"]),
            showarrow=False,
        )
    return fig

def short(s, n=45):
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "…"

def generic_bar(graph_df, x_axis, y_axis, chosen):
    figure = px.bar(
        graph_df, x=x_axis, y=y_axis, color=chosen, barmode="group",
        color_discrete_sequence=CHART_COLORS,
    )
    figure.update_traces(marker_cornerradius=0, marker_line_width=0)
    figure.update_layout(bargap=0.3, bargroupgap=0.06)
    return polish(figure, grid="y")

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
        color_discrete_sequence=CHART_COLORS,
        category_orders={x_axis: sorted(graph_df[order].unique())}
    )

    figure.update_xaxes(type='category')
    figure.update_traces(marker_line_width=0)
    figure.update_traces(marker_cornerradius=0, marker_line_width=0)
    figure.update_layout(bargap=0.25)
    return polish(figure, grid="y")


def line_graph(graph_df, chosen, title=None):
    title = "" if title is None else title

    figure = px.line(
        graph_df,
        markers=True,
        title=title,
        line_shape="spline",
        color_discrete_sequence=CHART_COLORS,
        labels={"Hour": "Hour", "value": "Count", "variable": chosen},
    )
    figure.update_traces(
        line=dict(width=2.5, smoothing=0.2),
        marker=dict(size=6, line=dict(width=1.5, color=CHART_THEME["surface"])),
    )
    polish(figure, grid="y", legend_title=chosen, hovermode="x unified")
    figure.update_xaxes(tickmode="linear", dtick=1)
    figure.update_yaxes(rangemode="tozero")
    return figure

def pareto_chart(df, x_axis, y_axis_bar, y_axis_line):
    t = CHART_THEME
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df[x_axis], y=df[y_axis_bar], name=y_axis_bar, yaxis="y1",
        marker=dict(color=CHART_COLORS[0], cornerradius=0, line=dict(width=0)),
    ))
    fig.add_trace(go.Scatter(
        x=df[x_axis], y=df[y_axis_line], name="Cumulative %", yaxis="y2",
        mode="lines+markers",
        line=dict(color=CHART_COLORS[2], width=3, shape="spline", smoothing=0.6),
        marker=dict(size=7, color=CHART_COLORS[2], line=dict(width=2, color=t["surface"])),
    ))

    polish(
        fig, grid="y",
        hovermode="x unified", bargap=0.3,
        margin=dict(t=56, l=56, r=56, b=36),
    )
    fig.update_layout(
        xaxis=dict(title=x_axis),
        yaxis=dict(title=y_axis_bar, rangemode="tozero"),
        yaxis2=dict(
            title="Cumulative %", overlaying="y", side="right", range=[0, 105],
            ticksuffix="%", showgrid=False, zeroline=False, showline=False, ticks="",
            tickfont=dict(size=11, color=t["muted"]), title_font_size=11,
        ),
    )
    return fig

def bump_graph(df, x, entity, rank, top_n=10, highlight=(), spline=True):
    """
    sourced from: https://plotly.com/blog/bump-chart-guide/?utm_source=chatgpt.com
    """
    t = CHART_THEME
    unique_highlight = list(dict.fromkeys(highlight))
    colors = {e: CHART_COLORS[i % len(CHART_COLORS)] for i, e in enumerate(unique_highlight)}
    present = set(df[x].dropna())
    if isinstance(df[x].dtype, pd.CategoricalDtype):
        xs = [v for v in df[x].cat.categories if v in present]
    else:
        xs = sorted(present)
    df = df.assign(**{x: df[x].astype(object)})
    shown = df.loc[df[rank] <= top_n, entity].unique()
    fig = go.Figure()
    for e in sorted(shown, key=lambda e: e in colors):
        hl = e in colors
        r = df[df[entity] == e].set_index(x)[rank].reindex(xs)
        r = r.where(r <= top_n)
        c = colors.get(e, NEUTRAL_LINE)
        fig.add_trace(go.Scatter(
            x=xs, y=r, name=e, mode="lines+markers", connectgaps=False,
            line=dict(color=c, width=4 if hl else 2,
                      shape="spline" if spline else "linear", smoothing=0.7),
            marker=dict(color=c, size=11 if hl else 6,
                        line=dict(width=2 if hl else 0, color=t["surface"])),
            hovertemplate="<b>%{fullData.name}</b><br>Rank #%{y:.0f}<extra></extra>",
        ))
        for i, side, shift in ((0, "right", -12), (-1, "left", 12)):
            if pd.notna(r.iloc[i]):
                fig.add_annotation(
                    x=xs[i], y=r.iloc[i], text=e, xanchor=side, xshift=shift,
                    showarrow=False,
                    font=dict(color=c if hl else t["muted"], size=12 if hl else 11),
                )
    polish(fig, grid=None, show_legend=False, margin=dict(l=40, r=40, t=40, b=40))
    fig.update_yaxes(range=[top_n + 0.7, 0.7], visible=False)
    fig.update_xaxes(tickvals=xs, showgrid=False)
    return fig


def pie_graph(graph_df, value_col, name_col, title=None):
    t = CHART_THEME
    figure = px.pie(
        graph_df, values=value_col, names=name_col, hole=0.55, title=title,
        color_discrete_sequence=CHART_COLORS,
    )
    figure.update_traces(
        textposition="outside", textinfo="percent",
        textfont=dict(size=12, color=t["text"]),
        marker=dict(line=dict(color=t["surface"], width=2)),
        hovertemplate="<b>%{label}</b><br>%{value:,} (%{percent})<extra></extra>",
    )
    if graph_df.empty:
        figure.add_annotation(
            text="No data for the selected filters",
            x=0.5, y=0.5, xref="paper", yref="paper",
            showarrow=False, font=dict(size=13, color=t["muted"]),
        )
    polish(
        figure, grid=None,
        legend=dict(orientation="v", x=1.02, y=0.5, yanchor="middle", font=dict(size=11)),
        margin=dict(t=56, b=40, l=40, r=24),
    )
    return figure

def tree_map(df, constant, layer_list, value, color, hover_value = None):
    """
    sourced from https://plotly.com/python/treemaps/
    """
    t = CHART_THEME
    scale = [[0, CHART_COLORS[4]], [0.5, t["neutral"]], [1, CHART_COLORS[0]]]
    fig = px.treemap(
        df, path=[px.Constant(constant), *layer_list], values=value,
        color=color, hover_data=hover_value if hover_value else [],
        color_continuous_scale=scale,
        color_continuous_midpoint=np.average(df[color], weights=df[value]),
    )
    fig.update_traces(
        marker=dict(cornerradius=0, line=dict(width=0)),
        tiling=dict(pad=3),
        root_color="rgba(0,0,0,0)",
    )
    return polish(fig, grid=None, margin=dict(t=48, l=8, r=8, b=8))


def clock(df):
    t = CHART_THEME
    s = df.set_index("hour")["Total Count"].reindex(range(24), fill_value=0)
    fig = go.Figure(go.Barpolar(
        r=s.values, theta=[h * 15 + 7.5 for h in s.index], width=15,
        hovertext=[f"{h}:00" for h in s.index],
        hovertemplate="%{hovertext}<br>%{r:,}<extra></extra>",
        marker=dict(color=s.values, colorscale=SEQUENTIAL,
                    line=dict(width=1.5, color=t["surface"])),
    ))
    fig.update_layout(polar=dict(
        bgcolor="rgba(0,0,0,0)",
        hole=0.2,
        angularaxis=dict(
            direction="clockwise", rotation=90, tickvals=list(range(0, 360, 45)),
            ticktext=[f"{h}:00" for h in range(0, 24, 3)],
            showline=False, gridcolor=t["grid"], tickfont=dict(size=11, color=t["muted"]),
        ),
        radialaxis=dict(showticklabels=False, showline=False, ticks="", gridcolor=t["grid"]),
    ))
    return polish(fig, grid=None, show_legend=False, margin=dict(t=30, b=30, l=40, r=40))

def streaks_graph(graph_df, x_start, x_end, y_axis, chosen):
    figure = px.timeline(
        graph_df, x_start=x_start, x_end=x_end, y=y_axis, color=chosen,
        color_continuous_scale=SEQUENTIAL,
        color_discrete_sequence=CHART_COLORS,
    )
    figure.update_traces(marker_cornerradius=0, marker_line_width=0)
    polish(figure, grid="x", bargap=0.35)
    figure.update_yaxes(autorange="reversed", title=None)
    return figure


def scatter_graph(graph_df, x_axis, y_axis, size_value, hover_value=None):
    figure = px.scatter(
        graph_df, x=x_axis, y=y_axis, size=size_value, hover_name=hover_value,
        size_max=40, color_discrete_sequence=CHART_COLORS,
    )
    figure.update_traces(
        marker=dict(opacity=0.7, line=dict(width=1, color=CHART_THEME["surface"]))
    )
    return polish(figure, grid="both")

def scatter_length_distribution(graph_df, x_axis = "video_length", y_axis = "count"):
    graph_df = graph_df.copy()
    thresholds = [0, 1, 2, 5, 10, 20, 30, 60, 100, 200, 300, 600, 1200]

    graph_df["video_length_log"] = np.log1p(graph_df[x_axis])
    graph_df["bubble_size"] = np.sqrt(graph_df[y_axis])

    figure = px.scatter(
        graph_df, x="video_length_log", y=y_axis, size="bubble_size",
        color_discrete_sequence=CHART_COLORS,
    )

    upper_bound = graph_df[x_axis].max() if len(graph_df) > 0 else 0
    tick_mins = [m for m in thresholds if m <= upper_bound * 1.1]

    figure.update_traces(
        marker=dict(opacity=0.7, line=dict(width=1, color=CHART_THEME["surface"])),
        customdata=np.column_stack([graph_df[x_axis], graph_df[y_axis]]),
        hovertemplate=(
            "<b>Video Length:</b> %{customdata[0]:.1f} min<br>"
            "<b>Count:</b> %{customdata[1]:,}<extra></extra>"
        ),
    )
    polish(figure, grid="both")
    figure.update_xaxes(
        tickmode="array",
        tickvals=np.log1p(tick_mins),
        ticktext=[f"{m} m" for m in tick_mins],
        title_text="Video Length in mins",
    )
    return figure

def dot_plot(df, label, series, names=None, sort_by=None, log=False):
    """
    sourced from https://plotly.com/blog/dot-plot-guide/
    Draws a thin connector between the dots of each row (dumbbell style).
    """
    t = CHART_THEME
    names = names or series
    d = df.sort_values(sort_by or series[0])
    fig = go.Figure()

    if len(series) > 1:
        xs, ys = [], []
        lows, highs = d[series].min(axis=1), d[series].max(axis=1)
        for lbl, lo, hi in zip(d[label], lows, highs):
            xs += [lo, hi, None]
            ys += [lbl, lbl, None]
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", hoverinfo="skip", showlegend=False,
            line=dict(width=3, color=NEUTRAL_LINE),
        ))

    for col, name, color in zip(series, names, CHART_COLORS):
        fig.add_trace(go.Scatter(
            x=d[col], y=d[label], mode="markers", name=name,
            marker=dict(size=12, color=color, line=dict(width=2, color=t["surface"])),
        ))

    polish(fig, grid="y")
    fig.update_yaxes(categoryorder="array", categoryarray=list(d[label]), griddash="dot")
    fig.update_xaxes(type="log" if log else "linear")
    return fig



def week_and_day(d):
    """Column (weeks since the Monday on or before Jan 1) and row (0 = Monday)."""
    jan1 = pd.Timestamp(d.year, 1, 1)
    return (d - jan1 + pd.Timedelta(days=jan1.weekday())).days // 7, d.weekday()


def make_calendar_heatmap(df, date, value, colorscale="Blues", zmid=None):
    """
    sourced from: https://plotly.com/blog/calendar-heatmap-guide/
    colorscale="Blues" (the old default) now means "use the theme's scale";
    pass any other plotly colorscale name or list to override it.
    """
    t = CHART_THEME
    VERTICAL_SPACE_DEFAULT = 0.04
    HEIGHT_DEFAULT = 180

    scale = SEQUENTIAL if colorscale in (None, "Blues") else colorscale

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
            colorscale=[[0, t["empty"]], [1, t["empty"]]],
            showscale=False, xgap=3, ygap=3, hoverinfo="skip"
        ), i, 1)

        fig.add_trace(go.Heatmap(
            x=x, y=y, z=s.reindex(days),
            coloraxis="coloraxis", xgap=3, ygap=3,
            customdata=days.strftime("%b %d, %Y"),
            hoverongaps=False,
            hovertemplate="%{customdata}: %{z}<extra></extra>"
        ), i, 1)

        fig.update_xaxes(
            tickvals=[week_and_day(pd.Timestamp(year, m, 15))[0]
                      for m in range(1, 13)],
            ticktext=MONTHS,
            side="top",
            row=i, col=1
        )

        fig.update_yaxes(
            tickvals=[0, 2, 4, 6],
            ticktext=["Mon", "Wed", "Fri", "Sun"],
            autorange="reversed",
            title_text=str(year),
            row=i, col=1
        )

    fig.update_layout(coloraxis=dict(colorscale=scale, cmid=zmid))
    return polish(
        fig, grid=None, show_legend=False,
        height=max(HEIGHT_DEFAULT, 145 * len(years) + 50),
        autosize=True,
        margin=dict(l=55, r=20, t=40, b=20),
    )

def heatmap_graph(graph_df, x_label = "Week Number", y_label = "Week Day"):
    """
    Heatmap that can be used for year and month selection
    """
    figure = px.imshow(
        graph_df,
        labels=dict(x=x_label, y=y_label),
        color_continuous_scale=SEQUENTIAL,
    )
    figure.update_traces(xgap=3, ygap=3)
    return polish(figure, grid=None, show_legend=False, margin=dict(t=40, b=40, l=48, r=24))


def cluster_graph(G, comm, ci, strength, max_s, pos, n_labels=25):
    """
    Creates graphs for each cluster
    """
    t = CHART_THEME
    edge_widths = NETWORKS_STYLE["edge_widths"]
    color = CHART_COLORS[ci % len(CHART_COLORS)]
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
            line=dict(width=width, color=NEUTRAL_LINE),
        ))

    nodes = list(H.nodes())
    s = {n: strength.get(n, 0) for n in nodes}
    fig.add_trace(go.Scatter(
        x=[pos[n][0] for n in nodes],
        y=[pos[n][1] for n in nodes],
        mode="markers+text",
        text=[str(n) if n in labelled else "" for n in nodes],
        textposition="top center",
        textfont=dict(size=11, color=t["text"]),
        hovertext=[f"{n}<br>strength: {s[n]:.1f}" for n in nodes],
        hoverinfo="text",
        marker=dict(
            color=color,
            opacity=0.9,
            size=[8 + 22 * math.sqrt(s[n] / max_s) for n in nodes],
            line=dict(width=1.5, color=t["surface"]),
        ),
        showlegend=False,
    ))

    polish(fig, grid=None, show_legend=False, height=700, margin=dict(t=48, l=10, r=10, b=10))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x")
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

def detail_row(label, value, component_id):
    return dmc.Group(
        [
            dmc.Text(label, fw=600, w=90),
            dmc.Text(value, id=component_id, c="green")
        ],
        gap="sm", mb=15, wrap="nowrap", style={"wordBreak": "break-word"}
    )

def password_input(component_id, label, placeholder):
    return dmc.PasswordInput(
        id=component_id, label=label, placeholder=placeholder,
        size="md", mb=20, n_submit=0,
        leftSection=DashIconify(icon="bi:shield-lock", width=20)
    )

def countdown(time):
    remaining = max(60 - time, 0)

    if remaining == 0:
        return False, "You can now request code now"

    return True, f"Remaining time: {remaining} seconds"

def error(message, outputs=3):
    text = dmc.Text(message, c="red", size="sm", ta="center", mt=12)
    if outputs == 1:
        return text
    return (text,) + (no_update,) * (outputs - 1)

def filter_data(table_df, search):
    return table_df[table_df.astype(str).apply(lambda c: c.str.contains(search, case=False, regex=False)).any(axis=1)]