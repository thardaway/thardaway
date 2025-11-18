"""
Requirement Convergence Dashboard Component
Implements RIRM-22 - View testing requirement overlaps between programs
"""

from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from config import PROGRAM_INFO, COLOR_SCHEME


def create_convergence_dashboard(df: pd.DataFrame):
    """
    Create dashboard showing requirement convergence between programs

    Features:
    - Venn diagram of control overlaps
    - Matrix view of shared requirements
    - Convergence metrics and statistics
    - Interactive filtering
    """

    if df.empty:
        return dbc.Alert("No data available for convergence analysis.", color="warning")

    # Calculate convergence statistics
    convergence_stats = calculate_convergence_stats(df)

    component = html.Div([
        # Summary Cards
        dbc.Row([
            dbc.Col([
                create_stat_card(
                    "Total Requirements",
                    len(df),
                    "fas fa-list",
                    "primary"
                )
            ], md=3),
            dbc.Col([
                create_stat_card(
                    "Shared Controls",
                    convergence_stats['shared_controls'],
                    "fas fa-share-alt",
                    "success"
                )
            ], md=3),
            dbc.Col([
                create_stat_card(
                    "Convergence Rate",
                    f"{convergence_stats['convergence_rate']:.1f}%",
                    "fas fa-compress",
                    "info"
                )
            ], md=3),
            dbc.Col([
                create_stat_card(
                    "Unique Controls",
                    convergence_stats['unique_controls'],
                    "fas fa-star",
                    "warning"
                )
            ], md=3),
        ], className="mb-4"),

        # Convergence Visualizations
        dbc.Row([
            # Program Overlap Chart
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Program Overlap Matrix"),
                    dbc.CardBody([
                        dcc.Graph(
                            id='overlap-matrix',
                            figure=create_overlap_matrix(df)
                        )
                    ])
                ])
            ], md=6),

            # Control Distribution
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Control Distribution by Program"),
                    dbc.CardBody([
                        dcc.Graph(
                            id='control-distribution',
                            figure=create_control_distribution(df)
                        )
                    ])
                ])
            ], md=6),
        ], className="mb-4"),

        # Detailed Overlap Analysis
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Shared Requirements Analysis"),
                    dbc.CardBody([
                        create_shared_requirements_table(df)
                    ])
                ])
            ])
        ], className="mb-4"),

        # Program Pair Analysis
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Compare Two Programs"),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Program 1"),
                                dcc.Dropdown(
                                    id='program-1-select',
                                    options=[{'label': p, 'value': p} for p in df['program'].unique()],
                                    value=df['program'].unique()[0] if len(df['program'].unique()) > 0 else None
                                )
                            ], md=5),
                            dbc.Col([
                                dbc.Label("Program 2"),
                                dcc.Dropdown(
                                    id='program-2-select',
                                    options=[{'label': p, 'value': p} for p in df['program'].unique()],
                                    value=df['program'].unique()[1] if len(df['program'].unique()) > 1 else None
                                )
                            ], md=5),
                            dbc.Col([
                                dbc.Label(" ", className="d-block"),
                                dbc.Button("Compare", id="compare-btn", color="primary", className="w-100")
                            ], md=2)
                        ]),
                        html.Div(id='comparison-result', className="mt-3")
                    ])
                ])
            ])
        ])
    ])

    return component


def create_stat_card(title, value, icon, color):
    """Create a statistics card"""
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                html.I(className=f"{icon} fa-2x text-{color} mb-2"),
                html.H3(value, className="mb-0"),
                html.P(title, className="text-muted mb-0")
            ], className="text-center")
        ])
    ], className="shadow-sm")


def calculate_convergence_stats(df: pd.DataFrame) -> dict:
    """Calculate convergence statistics"""
    # Group by control to find shared controls
    control_programs = df.groupby('control_id')['program'].apply(set).reset_index()

    # Count controls shared across multiple programs
    shared_controls = len(control_programs[control_programs['program'].apply(len) > 1])

    # Count unique controls (only in one program)
    unique_controls = len(control_programs[control_programs['program'].apply(len) == 1])

    # Calculate convergence rate
    total_controls = len(control_programs)
    convergence_rate = (shared_controls / total_controls * 100) if total_controls > 0 else 0

    return {
        'shared_controls': shared_controls,
        'unique_controls': unique_controls,
        'convergence_rate': convergence_rate
    }


def create_overlap_matrix(df: pd.DataFrame):
    """Create overlap matrix heatmap"""
    programs = df['program'].unique()

    # Create matrix of overlaps
    matrix = []
    for prog1 in programs:
        row = []
        controls1 = set(df[df['program'] == prog1]['control_id'])
        for prog2 in programs:
            controls2 = set(df[df['program'] == prog2]['control_id'])
            overlap = len(controls1 & controls2)
            row.append(overlap)
        matrix.append(row)

    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=programs,
        y=programs,
        colorscale='Blues',
        text=matrix,
        texttemplate='%{text}',
        textfont={"size": 14},
        hoverongaps=False
    ))

    fig.update_layout(
        title="Number of Overlapping Controls",
        xaxis_title="Program",
        yaxis_title="Program",
        height=400
    )

    return fig


def create_control_distribution(df: pd.DataFrame):
    """Create control distribution chart"""
    program_counts = df.groupby('program').size().reset_index(name='count')

    fig = px.bar(
        program_counts,
        x='program',
        y='count',
        color='program',
        color_discrete_map={
            prog: PROGRAM_INFO[prog]['color']
            for prog in PROGRAM_INFO.keys()
        },
        title="Number of Requirements by Program",
        labels={'count': 'Number of Requirements', 'program': 'Program'}
    )

    fig.update_layout(
        showlegend=False,
        height=400
    )

    return fig


def create_shared_requirements_table(df: pd.DataFrame):
    """Create table showing shared requirements"""
    # Find controls that appear in multiple programs
    control_groups = df.groupby('control_id').agg({
        'program': lambda x: ', '.join(sorted(set(x))),
        'control_name': 'first'
    }).reset_index()

    # Filter for shared controls only
    shared = control_groups[control_groups['program'].str.contains(',')]

    if shared.empty:
        return dbc.Alert("No shared requirements found between programs.", color="info")

    table_data = []
    for _, row in shared.head(10).iterrows():
        table_data.append(
            html.Tr([
                html.Td(row['control_id']),
                html.Td(row['control_name']),
                html.Td([
                    dbc.Badge(prog.strip(), color="primary", className="me-1")
                    for prog in row['program'].split(',')
                ])
            ])
        )

    return html.Div([
        dbc.Table([
            html.Thead([
                html.Tr([
                    html.Th("Control ID"),
                    html.Th("Control Name"),
                    html.Th("Programs")
                ])
            ]),
            html.Tbody(table_data)
        ], bordered=True, hover=True, responsive=True, striped=True),
        html.Small(f"Showing top 10 of {len(shared)} shared controls", className="text-muted")
    ])


# Callbacks for program comparison
from dash import Input, Output, State, callback


@callback(
    Output('comparison-result', 'children'),
    Input('compare-btn', 'n_clicks'),
    State('program-1-select', 'value'),
    State('program-2-select', 'value'),
    prevent_initial_call=True
)
def compare_programs(n_clicks, prog1, prog2):
    """Compare two programs and show overlap details"""
    if not prog1 or not prog2 or prog1 == prog2:
        return dbc.Alert("Please select two different programs to compare.", color="warning")

    from utils.data_loader import load_requirements_data
    df = load_requirements_data()

    # Get controls for each program
    controls1 = set(df[df['program'] == prog1]['control_id'])
    controls2 = set(df[df['program'] == prog2]['control_id'])

    # Calculate overlaps
    shared = controls1 & controls2
    unique_to_1 = controls1 - controls2
    unique_to_2 = controls2 - controls1

    return dbc.Card([
        dbc.CardBody([
            html.H5(f"Comparison: {prog1} vs {prog2}"),
            html.Hr(),
            dbc.Row([
                dbc.Col([
                    html.Strong("Shared Controls:"),
                    html.H4(len(shared), className="text-success")
                ], md=4),
                dbc.Col([
                    html.Strong(f"Unique to {prog1}:"),
                    html.H4(len(unique_to_1), className="text-primary")
                ], md=4),
                dbc.Col([
                    html.Strong(f"Unique to {prog2}:"),
                    html.H4(len(unique_to_2), className="text-info")
                ], md=4),
            ]),
            html.Hr(),
            html.P([
                "Overlap Rate: ",
                html.Strong(f"{len(shared) / len(controls1 | controls2) * 100:.1f}%")
            ])
        ])
    ], color="light", className="mt-3")
