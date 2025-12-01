"""
Searchable Requirements Table Component
Implements RIRM-21, RIRM-25, RIRM-26
"""

from dash import html, dcc, dash_table, Input, Output, callback
import dash_bootstrap_components as dbc
import pandas as pd


def create_search_table(df: pd.DataFrame):
    """
    Create searchable and filterable requirements table

    Features:
    - Search by program, control, application
    - Filter by multiple criteria
    - View detailed requirement information
    - Export capabilities
    """

    # Ensure dataframe has required columns
    if df.empty:
        return dbc.Alert("No requirements data available.", color="warning")

    component = html.Div([
        # Search and Filter Controls
        dbc.Row([
            dbc.Col([
                dbc.Label("Search All Fields"),
                dbc.Input(
                    id="search-input",
                    type="text",
                    placeholder="Search requirements...",
                    debounce=True,
                    className="mb-3"
                )
            ], md=4),
            dbc.Col([
                dbc.Label("Filter by Program"),
                dcc.Dropdown(
                    id="program-filter",
                    options=[{'label': 'All Programs', 'value': 'all'}] +
                            [{'label': prog, 'value': prog} for prog in df['program'].unique()],
                    value='all',
                    clearable=False,
                    className="mb-3"
                )
            ], md=3),
            dbc.Col([
                dbc.Label("Filter by Application"),
                dcc.Dropdown(
                    id="application-filter",
                    options=[{'label': 'All Applications', 'value': 'all'}] +
                            [{'label': app, 'value': app} for app in df['application'].unique() if pd.notna(app)],
                    value='all',
                    clearable=False,
                    className="mb-3"
                )
            ], md=3),
            dbc.Col([
                dbc.Label("Actions"),
                html.Div([
                    dbc.Button(
                        [html.I(className="fas fa-download me-2"), "Export"],
                        id="export-btn",
                        color="primary",
                        size="sm",
                        className="w-100"
                    )
                ])
            ], md=2)
        ], className="mb-3"),

        # Requirements Table
        dbc.Row([
            dbc.Col([
                dash_table.DataTable(
                    id='requirements-table',
                    columns=[
                        {'name': 'ID', 'id': 'requirement_id', 'type': 'text'},
                        {'name': 'Program', 'id': 'program', 'type': 'text'},
                        {'name': 'Control ID', 'id': 'control_id', 'type': 'text'},
                        {'name': 'Control Name', 'id': 'control_name', 'type': 'text'},
                        {'name': 'Description', 'id': 'requirement_description', 'type': 'text'},
                        {'name': 'Evidence Type', 'id': 'evidence_type', 'type': 'text'},
                        {'name': 'Frequency', 'id': 'frequency', 'type': 'text'},
                        {'name': 'Application', 'id': 'application', 'type': 'text'},
                        {'name': 'Capability', 'id': 'capability', 'type': 'text'},
                    ],
                    data=df.to_dict('records'),
                    filter_action='native',
                    sort_action='native',
                    sort_mode='multi',
                    page_action='native',
                    page_current=0,
                    page_size=20,
                    style_table={'overflowX': 'auto'},
                    style_cell={
                        'textAlign': 'left',
                        'padding': '10px',
                        'minWidth': '100px',
                        'maxWidth': '300px',
                        'whiteSpace': 'normal',
                        'height': 'auto',
                        'fontFamily': '"Segoe UI", Arial, sans-serif',
                        'fontSize': '14px',
                    },
                    style_header={
                        'backgroundColor': 'rgb(230, 230, 230)',
                        'fontWeight': 'bold',
                        'fontFamily': '"Segoe UI", Arial, sans-serif',
                        'fontSize': '15px',
                    },
                    style_data_conditional=[
                        {
                            'if': {'row_index': 'odd'},
                            'backgroundColor': 'rgb(248, 248, 248)'
                        },
                        {
                            'if': {'column_id': 'program'},
                            'fontWeight': 'bold'
                        }
                    ],
                    row_selectable='single',
                    selected_rows=[],
                    export_format='xlsx',
                    export_headers='display',
                ),
            ])
        ]),

        # Selected Requirement Details Panel
        dbc.Row([
            dbc.Col([
                html.Div(id='requirement-details', className="mt-4")
            ])
        ])
    ])

    return component


@callback(
    Output('requirements-table', 'data'),
    Input('search-input', 'value'),
    Input('program-filter', 'value'),
    Input('application-filter', 'value'),
)
def filter_requirements(search_value, program_filter, application_filter):
    """
    Filter requirements table based on search and filter criteria
    """
    from utils.data_loader import load_requirements_data

    df = load_requirements_data()

    # Apply program filter
    if program_filter and program_filter != 'all':
        df = df[df['program'] == program_filter]

    # Apply application filter
    if application_filter and application_filter != 'all':
        df = df[df['application'] == application_filter]

    # Apply search filter across all text columns
    if search_value:
        search_value = search_value.lower()
        mask = df.astype(str).apply(
            lambda x: x.str.lower().str.contains(search_value, na=False)
        ).any(axis=1)
        df = df[mask]

    return df.to_dict('records')


@callback(
    Output('requirement-details', 'children'),
    Input('requirements-table', 'selected_rows'),
    Input('requirements-table', 'data'),
)
def display_requirement_details(selected_rows, table_data):
    """
    Display detailed information for selected requirement
    Implements RIRM-26
    """
    if not selected_rows or not table_data:
        return None

    row_data = table_data[selected_rows[0]]

    details_card = dbc.Card([
        dbc.CardHeader([
            html.H4([
                html.I(className="fas fa-info-circle me-2"),
                "Requirement Details"
            ])
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Strong("Requirement ID:"),
                    html.P(row_data.get('requirement_id', 'N/A'))
                ], md=3),
                dbc.Col([
                    html.Strong("Program:"),
                    dbc.Badge(row_data.get('program', 'N/A'), color="primary", className="ms-2")
                ], md=3),
                dbc.Col([
                    html.Strong("Control ID:"),
                    html.P(row_data.get('control_id', 'N/A'))
                ], md=3),
                dbc.Col([
                    html.Strong("Frequency:"),
                    html.P(row_data.get('frequency', 'N/A'))
                ], md=3),
            ], className="mb-3"),

            html.Hr(),

            dbc.Row([
                dbc.Col([
                    html.Strong("Control Name:"),
                    html.P(row_data.get('control_name', 'N/A'), className="text-muted")
                ], md=12),
            ], className="mb-3"),

            dbc.Row([
                dbc.Col([
                    html.Strong("Requirement Description:"),
                    html.P(row_data.get('requirement_description', 'N/A'), className="text-muted")
                ], md=12),
            ], className="mb-3"),

            dbc.Row([
                dbc.Col([
                    html.Strong("Evidence Type:"),
                    html.P(row_data.get('evidence_type', 'N/A'))
                ], md=4),
                dbc.Col([
                    html.Strong("Application:"),
                    html.P(row_data.get('application', 'N/A'))
                ], md=4),
                dbc.Col([
                    html.Strong("Capability:"),
                    html.P(row_data.get('capability', 'N/A'))
                ], md=4),
            ]),
        ])
    ], className="shadow")

    return details_card
