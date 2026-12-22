import dash
from dash import html, dcc
import dash_mantine_components as dmc
from dash_iconify import DashIconify

dash.register_page(__name__, path="/register", name="Register")

content = [
    dmc.Text("Create account", size="30px", fw=800, ta="center", mb=5),
    dmc.Text("Sign up and see your insights", c="dimmed", size="sm", ta="center", mb=30),
    dmc.Group(grow=True, gap=15, mb=20,
        children=[
            dmc.TextInput(id="register-given-name", label="First name", placeholder="Enter your first name here",
                        required=True, size="md"),
            dmc.TextInput(id="register-family-name", label="Last name", placeholder="Enter your last name here",
                        required=True, size="md")
        ]),
    dmc.TextInput(
        id="register_email", label="Email address", placeholder="Enter your email here",
        required=True, size="md", mb=20,
        leftSection=DashIconify(icon="ic:round-alternate-email", width=20)
    ),
    dmc.PasswordInput(
        id="register_password", label="Password", placeholder="Create your password here",
        required=True, size="md", mb=25,
        leftSection= DashIconify(icon="bi:shield-lock", width=20)
    ),
    html.Button("Sign up", type="button", n_clicks=0, id="register_button", className="login-button"),
    dmc.Text(
        [
            "Already have an account? ",
            dcc.Link("Sign in", href="/login")
        ],
        c="dimmed", size="sm", ta="center", mt=25
    )
]
layout = dmc.Center(
    dmc.Paper(
        shadow="lg",
        p=45,
        radius="lg",
        w="100%",
        maw=520,
        children=content
    ),
    mih="100vh",
    p="md"
)