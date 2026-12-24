import dash
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc

from dash import dcc, html

from .profile_sub.profile_sidebar import sidebar_profile
from .profile_sub.email_topic import email_layout
from .profile_sub.password_topic import password_layout
from .profile_sub.delete_topic import delete_layout

def title(topic=None):
    return f"Profile page: {topic}"


def description(topic=None):
    if topic == "email":
        return ""
    elif topic == "password":
        return ""
    elif topic == "delete":
        return ""

    return "Here is general info about the topics on this page"


dash.register_page(
    __name__,
    path_template="/profile/<topic>",
    title=title,
    description=description,
    path="/profile/email",
    redirect_from=["/profile", "/profile/"],
)


def layout(topic=None, **other_unknown_query_strings):

    if topic == "email":
        topic_card =  email_layout()
    elif topic == "password":
        topic_card =  password_layout()
    elif topic == "delete":
        topic_card =  delete_layout()
    else:
        topic_card= ""

    panel = dmc.Paper(topic_card, maw=480, mx="auto", p=35, radius="lg",
                      shadow="sm", withBorder=True)

    logout = html.A("Log out", href="/logout", className="btn btn-outline-danger btn-sm")

    top_bar = html.Div([logout], className="d-flex justify-content-between align-items-center")

    return html.Div([top_bar, html.Div(panel, style={"marginTop": "16px"})])
