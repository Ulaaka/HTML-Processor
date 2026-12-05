import dash_bootstrap_components as dbc
import dash

from .channels_sub.channels_side_bar import sidebar_channels
from .channels_sub.most_watched_topic import most_watched_layout
from .channels_sub.channel_month_topic import channel_month_layout
from .channels_sub.rabbit_hole import rabbit_hole_layout
from .channels_sub.forgotten_favorites_topic import forgotten_favorites_layout
from.channels_sub.channel_trend_topic import channel_trend_layout
"""
Commenting needs to done within this week, and latest month of channels section is missing, so either replace it or finish this.
Most of the insights use the same type of graph, so user interesting charts and add a feature to filter the types
Create an upload section where the user is able to upload their watch history and get it processed
Also, login system would be idea, for this to be done, needs to update the database, and security measures such  as encryption, and RSA
"""
def title(topic=None):
    return f"Channels page: {topic}"


def description(topic=None):
    if topic == "most_watched":
        return ""
    elif topic == "channel_month":
        return ""
    elif topic == "rabbit_hole":
        return ""
    elif topic == "forgotten_favorites":
        return ""
    elif topic == "channel_trend":
        return ""

    return "Here is general info about the topics on this page"


dash.register_page(
    __name__,
    path_template="/channels/<topic>",
    title=title,
    description=description,
    path="/channels/most_watched",
    redirect_from=["/channels", "/channels/"],
)

def layout(topic=None, **other_unknown_query_strings):

    if topic == "most_watched":
        topic_card =  most_watched_layout()
    elif topic == "channel_month":
        topic_card =  channel_month_layout()
    elif topic == "rabbit_hole":
        topic_card =  rabbit_hole_layout()
    elif topic == "forgotten_favorites":
        topic_card =  forgotten_favorites_layout()
    elif topic == "channel_trend":
        topic_card = channel_trend_layout()
    else:
        topic_card= ""

    return dbc.Row(
        [dbc.Col(sidebar_channels(f"/channels/{topic}"), width=2), dbc.Col([topic_card], width=10)]
    )

