import textwrap
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from .theme import CHART_COLORS, CHART_THEME, NEUTRAL_LINE, polish_graph


def create_horizontal_bar_graph(df, x, y, **kw):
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
    polish_graph(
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


def create_grouped_bar_graph(graph_df, x_axis, y_axis, chosen):
    figure = px.bar(
        graph_df, x=x_axis, y=y_axis, color=chosen, barmode="group",
        color_discrete_sequence=CHART_COLORS,
    )
    figure.update_traces(marker_cornerradius=0, marker_line_width=0)
    figure.update_layout(bargap=0.3, bargroupgap=0.06)
    return polish_graph(figure, grid="y")


def create_line_graph(graph_df, chosen, title=None):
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
    polish_graph(figure, grid="y", legend_title=chosen, hovermode="x unified")
    figure.update_xaxes(tickmode="linear", dtick=1)
    figure.update_yaxes(rangemode="tozero")
    return figure


def create_stacked_bar_graph(graph_df, chosen, x_axis, y_axis, hover, generic = True, title = None):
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
    return polish_graph(figure, grid="y")


def create_pareto_graph(df, x_axis, y_axis_bar, y_axis_line):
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

    polish_graph(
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


def create_pie_graph(graph_df, value_col, name_col, title=None):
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
    polish_graph(
        figure, grid=None,
        legend=dict(orientation="v", x=1.02, y=0.5, yanchor="middle", font=dict(size=11)),
        margin=dict(t=56, b=40, l=40, r=24),
    )
    return figure


def scatter_graph(graph_df, x_axis, y_axis, size_value, hover_value=None):
    figure = px.scatter(
        graph_df, x=x_axis, y=y_axis, size=size_value, hover_name=hover_value,
        size_max=40, color_discrete_sequence=CHART_COLORS,
    )
    figure.update_traces(
        marker=dict(opacity=0.7, line=dict(width=1, color=CHART_THEME["surface"]))
    )
    return polish_graph(figure, grid="both")


def create_scatter_length_distribution_graph(graph_df, x_axis="video_length", y_axis="count"):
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
    polish_graph(figure, grid="both")
    figure.update_xaxes(
        tickmode="array",
        tickvals=np.log1p(tick_mins),
        ticktext=[f"{m} m" for m in tick_mins],
        title_text="Video Length in mins",
    )
    return figure


def create_dot_graph(df, label, series, names=None, sort_by=None, log=False):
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

    polish_graph(fig, grid="y")
    fig.update_yaxes(categoryorder="array", categoryarray=list(d[label]), griddash="dot")
    fig.update_xaxes(type="log" if log else "linear")
    return fig
