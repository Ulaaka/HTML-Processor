
import networkx as nx
import plotly.graph_objects as go
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Output, Input
from visual_functions import cluster_graph
from queries.query_connection import query

def channel_network_layout():
    _, comms, strength, _ = get_network()
    SHOW_CHANNEL = 3

    options = []
    for index, comm in enumerate(comms):
        ranked = sorted(comm, key=lambda n: strength[n], reverse=True)
        label = f"Cluster {index + 1} · {len(comm)} nodes · {", ".join(str(c) for c in ranked[:SHOW_CHANNEL])}"
        options.append({"label": label, "value": index})

    return html.Div([
        dbc.Card(
            "Discover your pattern. Which channels are often followed by others",
            body=True,
            className="mt-2",
        ),
        html.Br(),
        dbc.Row([
            dbc.Col([
                html.H6("Select Cluster:", className="content"),
                dcc.Dropdown(
                    id="dropdown_channel_clusters",
                    options=options,
                    value=options[0]["value"],
                    clearable=False,
                ),
            ], md=6),
        ]),
        html.Br(),
        dcc.Graph(id="channel_cluster_graph"),
    ])

def get_network():
    score_board = query.channels_network()
    G = nx.Graph()
    for (a, b), w in score_board.items():
        if G.has_edge(a, b):
            G[a][b]["weight"] += w
        else:
            G.add_edge(a, b, weight=w)

    comms = nx.community.louvain_communities(G, weight="weight", seed=42)
    comms.sort(key=len, reverse=True)

    strength = dict(G.degree(weight="weight"))

    G = nx.Graph()
    for (a, b), w in score_board.items():
        if G.has_edge(a, b):
            G[a][b]["weight"] += w
        else:
            G.add_edge(a, b, weight=w)

    comms = nx.community.louvain_communities(G, weight="weight", seed=42)
    comms.sort(key=len, reverse=True)

    strength = dict(G.degree(weight="weight"))
    return G, comms, strength, max(strength.values(), default=1) or 1

def get_positions(ci):
    G, comms, _, _ = get_network()
    return nx.spring_layout(G.subgraph(comms[ci]), weight="weight", seed=42)


@callback(
    Output("channel_cluster_graph", "figure"),
    Input("dropdown_channel_clusters", "value"),
)
def update_channel_cluster(chosen_cluster):
    G, comms, strength, max_s = get_network()
    if chosen_cluster is None or chosen_cluster >= len(comms):
        return go.Figure()

    return cluster_graph(
        G, comms[chosen_cluster], chosen_cluster, strength, max_s,
        pos=get_positions(chosen_cluster),
    )
