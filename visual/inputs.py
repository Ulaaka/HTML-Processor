import dash_mantine_components as dmc
import dash_bootstrap_components as dbc
from dash import dcc, html
from dash_iconify import DashIconify


def create_button(
        id, label="Download CSV ⤓", md=2,
        col_class="ms-auto text-end", as_row=True, disabled=False,
        full_width=True, color=None, variant=None,
        leftSection=None, google_icon=False,
        className="login-button", **kwargs
    ):
    if google_icon and leftSection is None:
        leftSection = html.I(className="fab fa-google me-2")

    button = dmc.Button(
        label,
        id=id,
        n_clicks=0,
        disabled=disabled,
        fullWidth=full_width,
        color=color,
        variant=variant,
        leftSection=leftSection,
        className=className,
        **kwargs
    )
    if as_row:
        return dbc.Row([
            dbc.Col(button, md=md, className=col_class)
        ])
    return button


def create_date_range(id, first_day, last_day, name="Date Range", size=4, as_row=True):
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

    if as_row:
        return dbc.Row([col])

    return col


def create_slider(id, min_value, max_value, value, increment=1, is_range=False):
    if is_range:
        return dcc.RangeSlider(min_value, max_value, increment, value=value, id=id)

    return dcc.Slider(min_value, max_value, increment, value=value, id=id)


def create_dropdown(id, text, options=None, value=None, size=3, as_row=False):
    dropdown = dcc.Dropdown(id=id, options=options, value=value, clearable=False) if options else dcc.Dropdown(id=id)

    col = dbc.Col([dbc.Label(text, className="fw-bold text-dark"), dropdown], md=size)

    if as_row:
        return dbc.Row([col])
    return col


def create_single_day(id, min, max, name, size=4):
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


def create_number_input(id, name, value, size=4):
    return dbc.Col([
        dbc.Label(name, className="fw-bold text-dark"),
        dcc.Input(id=id, value=value, type="number", min=1),
    ], md=size)


def create_filter_details(row_list, name="Filters", open=True):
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


def create_number_range(name, min_id, max_id, value_list, size=6):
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


def create_password_input(id, label, placeholder):
    return dmc.PasswordInput(
        id=id, label=label, placeholder=placeholder,
        size="md", mb=20, n_submit=0,
        leftSection=DashIconify(icon="bi:shield-lock", width=20)
    )


def create_text_input(id, label, placeholder):
    return dmc.TextInput(
        id=id, label=label, placeholder=placeholder,
        required=True, size="md", mb=20,
        leftSection= DashIconify(icon="ic:round-alternate-email", width=20)
    )


def create_pin_input(id, length = 4):
    return dmc.PinInput(
        id=id,
        length=length,
        type="number",
        oneTimeCode=True,
        **{"aria-label": "One Time Code"}
    )


def create_upload_button(id, type, text):
    return dcc.Upload(
        id=id,
        accept=type,
        multiple=False,
        children=dmc.Stack(
            align="center",
            gap=8,
            children=
            [
                DashIconify(icon="mdi:cloud-upload-outline", width=52),
                dmc.Text(text, fw=600)
            ]
        )
    )


def create_checkbox(id, label):
    return  dmc.Checkbox(
        id=id,
        label=label,
        checked=False, mb=20
    )
