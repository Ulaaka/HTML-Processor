import plotly.express as px
import dash_bootstrap_components as dbc
from dash import dcc, html

_CELL = {"backgroundColor": "var(--card)", "color": "var(--text)"}

TABLE_STYLE = dict(
    page_size=10,
    sort_action="native",
    style_table={"overflowX": "auto"},
    style_header={**_CELL, "fontWeight": "600", "border": "none",
                  "borderBottom": "1px solid var(--border)"},
    style_data=_CELL,
    style_cell={"border": "none", "borderBottom": "1px solid var(--border)", "padding": "8px 12px",
                "textAlign": "left", "fontFamily": "inherit", "fontSize": "0.9rem",
                "maxWidth": 320, "overflow": "hidden", "textOverflow": "ellipsis"},
)

CHART_COLORS = [
    "#1C8FE3", "#12A594", "#D98E04", "#8E5BD9", "#D9487D",
    "#0E9BB5", "#5E9E2F", "#E0672B", "#77808C", "#A8578C",
]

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


TIMELINE_CENTRE = {
    "position": "absolute", "left": "50%", "top": 0, "bottom": 0,
    "width": "2px", "background": "#dee2e6", "transform": "translateX(-50%)",
}


NETWORKS_STYLE = {
    "palette": px.colors.qualitative.Plotly + px.colors.qualitative.Set2,
    "edge_widths": [0.5, 1.0, 2.0, 3.5],
}


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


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


def polish_graph(fig, grid="y", show_legend=True, legend_title="", **layout):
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

def graph_card(title, graph_id, width, col_id=None, title_id=None):
    """
    Card for holding a graph
    """
    title_props = {"id": title_id} if title_id else {}
    col_props = {"id": col_id} if col_id else {}
    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H6(title, className="graph-title", **title_props),
                dcc.Graph(id=graph_id, config={"displayModeBar": False}),
            ]),
            className="graph-card h-100",
        ),
        xs=12,
        lg=width,
        **col_props
    )


def style_graph(fig, height):
    """Style graph to sit in a card"""
    fig.update_layout(
        title_text="",
        height=height,
        margin=dict(l=8, r=8, t=32, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", y=1.02, yanchor="bottom", title_text=""),
    )
    fig.update_xaxes(showgrid=False)
    return fig
