
import networkx as nx
import plotly.graph_objects as go
from dash import html, dcc, callback, Output, Input
import dash_mantine_components as dmc

from utils.helpers import get_query
from utils.helpers import create_id_name
from queries.duckdb.cache import user_cache
from visual import (
    create_cluster_graph,
    create_dropdown,
    create_card,
    create_filter_panel
)

PAGE_NAME = "channel_network"
name_dict = create_id_name(page_name=PAGE_NAME)

GRAPH_ID = name_dict["graph"]
CLUSTER_DROPDOWN_ID = name_dict["dropdown"] + "_channel_clusters"


def channel_network_layout():
    _, comms, strength, _ = get_network()
    SHOW_CHANNEL = 3

    options = []
    for index, comm in enumerate(comms):
        ranked = sorted(comm, key=lambda n: strength[n], reverse=True)
        label = f"Cluster {index + 1} · {len(comm)} nodes · {', '.join(str(c) for c in ranked[:SHOW_CHANNEL])}"
        options.append({"label": label, "value": index})

    if not options:
        return dmc.Text("Data is too small to find channel patterns", c="dimmed", ta="center", mt="lg")

    cluster_dropdown = create_dropdown(
        id=CLUSTER_DROPDOWN_ID,
        text="Select Cluster:",
        options=options,
        value=options[0]["value"],
        size=6
    )

    card = create_card(name="Discover your pattern. Which channels are often followed by others")
    filter_panel = create_filter_panel(row_list=[cluster_dropdown])

    return html.Div([
        card,
        html.Br(),
        filter_panel,
        html.Br(),
        dcc.Graph(id=GRAPH_ID)
    ])

@user_cache
def get_network():
    score_board = get_query().channels_network()
    G = nx.Graph()

    for (a, b), w in score_board.items():
        if G.has_edge(a, b):
            G[a][b]["weight"] += w
        else:
            G.add_edge(a, b, weight=w)

    comms = nx.community.louvain_communities(G, weight="weight", seed=42)
    comms.sort(key=len, reverse=True)

    strength = dict(G.degree(weight="weight"))
    max_s = max(strength.values(), default=1) or 1
    return G, comms, strength, max_s


@user_cache
def get_positions(ci):
    G, comms, _, _ = get_network()
    return nx.spring_layout(G.subgraph(comms[ci]), weight="weight", seed=42)


@user_cache
def build_channel_cluster(chosen_cluster):
    G, comms, strength, max_s = get_network()

    if chosen_cluster is None or chosen_cluster < 0 or chosen_cluster >= len(comms):
        return go.Figure()

    return create_cluster_graph(
        G,
        comms[chosen_cluster],
        chosen_cluster,
        strength,
        max_s,
        pos=get_positions(chosen_cluster),
    )

@callback(
    Output(GRAPH_ID, "figure"),
    Input(CLUSTER_DROPDOWN_ID, "value"),
)
def update_channel_cluster(chosen_cluster):
    G, comms, strength, max_s = get_network()

    if chosen_cluster is None or chosen_cluster < 0 or chosen_cluster >= len(comms):
        return go.Figure()

    return create_cluster_graph(
        G,
        comms[chosen_cluster],
        chosen_cluster,
        strength,
        max_s,
        pos=get_positions(chosen_cluster),
    )
