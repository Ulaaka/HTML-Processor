import dash
from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify
dash.register_page(__name__, path="/login", name="Login")

login_button_style = {
    "background": "#E418C2ff",
    "padding": "8px 20px",
    "border": "none",
    "borderRadius": "20px",
    "color": "white",
    "fontSize": "16px",
    "width": "100%",
    "cursor": "pointer",
}

layout = dmc.Center(
    dmc.Paper(
        shadow="sm",
        p="30px",
        mt=60,
        children=[
            html.Div(
                style={"width": "300px"},
                children=[
                    dmc.Text("Sign in", size="xl", fw=700),
                    dmc.Text("Please log in to continue", c="gray", size="xs", mb=10),
                    dmc.TextInput(
                        label="Email",
                        placeholder="Enter your Email",
                        required=True,
                        mb=12,
                        leftSection=DashIconify(icon="ic:round-alternate-email", width=20),
                    ),
                    dmc.PasswordInput(
                        label="Password",
                        placeholder="Enter your password",
                        required=True,
                        mb=20,
                        leftSection=DashIconify(icon="bi:shield-lock", width=20),
                    ),
                    html.Button(
                        "Sign in",
                        type="button",
                        id="login-button",
                        style=login_button_style,
                    ),
                    dmc.Flex(
                        mt=10,
                        gap="xs",
                        align="center",
                        children=[
                            dmc.Text("Don't have an account?", c="gray", size="xs"),
                            html.A("Sign up", href="/register", style={"fontSize": "12px"}),
                        ],
                    ),
                ],
            )
        ],
    )
)
