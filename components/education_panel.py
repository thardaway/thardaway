"""
Compliance Program Education Panel
Implements RIRM-23, RIRM-27 - GRC Compliance Landscape Education
"""

from dash import html, dcc
import dash_bootstrap_components as dbc
from config import PROGRAM_INFO


def create_education_panel(programs_df=None):
    """
    Create educational panel about compliance programs

    Features:
    - Overview of each compliance program (FRC, SOC2, PCI)
    - Importance and "why it matters" content
    - Key controls and requirements
    - Program overlaps and relationships
    """

    component = dbc.Card([
        dbc.CardHeader([
            html.H5([
                html.I(className="fas fa-graduation-cap me-2"),
                "Compliance Program Guide"
            ], className="mb-0")
        ]),
        dbc.CardBody([
            # Program Selector
            dbc.Label("Select a Program to Learn More:"),
            dcc.Dropdown(
                id='education-program-select',
                options=[
                    {'label': f"{prog} - {PROGRAM_INFO[prog]['name']}", 'value': prog}
                    for prog in PROGRAM_INFO.keys()
                ],
                value='FRC',
                clearable=False,
                className="mb-3"
            ),

            # Program Details
            html.Div(id='program-education-content')
        ])
    ], className="shadow-sm h-100")

    return component


def create_program_details(program_key):
    """Create detailed educational content for a program"""
    if program_key not in PROGRAM_INFO:
        return dbc.Alert("Program information not available.", color="warning")

    info = PROGRAM_INFO[program_key]

    return html.Div([
        # Program Header
        dbc.Alert([
            html.H4([
                dbc.Badge(program_key, color="primary", className="me-2"),
                info['name']
            ], className="mb-2"),
            html.P(info['summary'], className="mb-0")
        ], color="light", className="border"),

        # Why It's Important
        html.Div([
            html.H6([
                html.I(className="fas fa-exclamation-circle me-2 text-danger"),
                "Why This Matters"
            ], className="mt-3 mb-2"),
            dbc.Card([
                dbc.CardBody([
                    html.P(info['importance'], className="mb-0")
                ])
            ], color="light")
        ]),

        # Key Controls
        html.Div([
            html.H6([
                html.I(className="fas fa-shield-alt me-2 text-success"),
                "Key Control Areas"
            ], className="mt-3 mb-2"),
            html.Ul([
                html.Li(control) for control in info['key_controls']
            ])
        ]),

        # Quick Facts
        html.Div([
            html.H6([
                html.I(className="fas fa-info-circle me-2 text-info"),
                "Quick Facts"
            ], className="mt-3 mb-2"),
            create_quick_facts(program_key)
        ])
    ])


def create_quick_facts(program_key):
    """Create quick facts section for a program"""
    facts = {
        'FRC': [
            "Required for federal contracts and government work",
            "Based on NIST and federal security standards",
            "Focuses on protecting sensitive government data",
            "Annual certification typically required"
        ],
        'SOC2': [
            "Developed by AICPA for service organizations",
            "Based on 5 Trust Service Principles",
            "Type I (point in time) or Type II (period of time)",
            "Often required by enterprise customers"
        ],
        'PCI': [
            "Mandatory for handling credit card data",
            "12 main requirements across 6 categories",
            "Levels 1-4 based on transaction volume",
            "Annual assessment required"
        ]
    }

    return dbc.ListGroup([
        dbc.ListGroupItem([
            html.I(className="fas fa-check-circle me-2 text-success"),
            fact
        ]) for fact in facts.get(program_key, [])
    ], flush=True)


# Comparison matrix for program overlaps
def create_program_comparison():
    """Create comparison of all programs"""
    comparison_data = {
        'Aspect': ['Primary Focus', 'Frequency', 'Audience', 'Cost', 'Complexity'],
        'FRC': ['Government Security', 'Annual', 'Federal Agencies', 'High', 'High'],
        'SOC2': ['Service Security', 'Annual/Bi-annual', 'Enterprise Clients', 'Medium', 'Medium'],
        'PCI': ['Payment Security', 'Annual', 'Payment Industry', 'Varies', 'High']
    }

    rows = []
    for i, aspect in enumerate(comparison_data['Aspect']):
        rows.append(html.Tr([
            html.Td(html.Strong(aspect)),
            html.Td(comparison_data['FRC'][i]),
            html.Td(comparison_data['SOC2'][i]),
            html.Td(comparison_data['PCI'][i])
        ]))

    return dbc.Table([
        html.Thead([
            html.Tr([
                html.Th("Aspect"),
                html.Th("FRC"),
                html.Th("SOC2"),
                html.Th("PCI")
            ])
        ]),
        html.Tbody(rows)
    ], bordered=True, hover=True, responsive=True, striped=True)


# Callback for program education
from dash import Input, Output, callback


@callback(
    Output('program-education-content', 'children'),
    Input('education-program-select', 'value')
)
def update_education_content(program):
    """Update education content based on selected program"""
    if not program:
        return dbc.Alert("Please select a program.", color="info")

    return create_program_details(program)
