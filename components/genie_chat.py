"""
Databricks Genie Chat Interface Component
Implements RIRM-23, RIRM-27 - AI-powered Q&A for compliance education
"""

from dash import html, dcc
import dash_bootstrap_components as dbc


def create_genie_interface():
    """
    Create Databricks Genie chat interface for AI-powered Q&A

    Features:
    - Natural language query interface
    - Integration with Databricks Genie Space
    - Context-aware responses about compliance requirements
    - Educational content delivery
    """

    component = html.Div([
        # Chat Interface Card
        dbc.Card([
            dbc.CardHeader([
                html.H4([
                    html.I(className="fas fa-robot me-2"),
                    "Databricks Genie - Compliance Assistant"
                ])
            ]),
            dbc.CardBody([
                # Info Alert
                dbc.Alert([
                    html.I(className="fas fa-lightbulb me-2"),
                    "Ask questions about compliance programs, requirements, controls, or application scope. "
                    "Example: 'What are the main differences between SOC2 and PCI requirements?'"
                ], color="info", className="mb-3"),

                # Suggested Questions
                html.Div([
                    html.H6("Suggested Questions:", className="mb-2"),
                    dbc.ButtonGroup([
                        dbc.Button(
                            "What controls overlap between FRC and SOC2?",
                            id="suggestion-1",
                            color="light",
                            size="sm",
                            className="mb-2"
                        ),
                        dbc.Button(
                            "Show PCI requirements for payment processing",
                            id="suggestion-2",
                            color="light",
                            size="sm",
                            className="mb-2"
                        ),
                        dbc.Button(
                            "What evidence is needed for access control?",
                            id="suggestion-3",
                            color="light",
                            size="sm",
                            className="mb-2"
                        ),
                    ], vertical=True, className="w-100 mb-3")
                ]),

                # Chat Input Area
                dbc.Row([
                    dbc.Col([
                        dbc.Textarea(
                            id="genie-input",
                            placeholder="Ask a question about compliance requirements...",
                            style={'minHeight': '100px'},
                            className="mb-2"
                        )
                    ], md=12)
                ]),

                dbc.Row([
                    dbc.Col([
                        dbc.Button(
                            [html.I(className="fas fa-paper-plane me-2"), "Ask Genie"],
                            id="genie-submit-btn",
                            color="primary",
                            className="w-100"
                        )
                    ], md=3),
                    dbc.Col([
                        dbc.Button(
                            [html.I(className="fas fa-eraser me-2"), "Clear"],
                            id="genie-clear-btn",
                            color="secondary",
                            outline=True,
                            className="w-100"
                        )
                    ], md=2)
                ]),

                # Loading Indicator
                html.Div(id="genie-loading", className="mt-3"),

                # Response Area
                html.Div(id="genie-response", className="mt-3"),

                # Chat History (optional)
                html.Div(id="genie-history", className="mt-4")
            ])
        ], className="shadow"),

        # Usage Tips
        dbc.Card([
            dbc.CardHeader("Tips for Best Results"),
            dbc.CardBody([
                html.Ul([
                    html.Li("Be specific about the program (FRC, SOC2, PCI) you're asking about"),
                    html.Li("Ask about specific controls, requirements, or applications"),
                    html.Li("Request comparisons between programs to understand overlaps"),
                    html.Li("Ask 'why' questions to understand the importance of requirements"),
                    html.Li("Query for evidence requirements and testing frequencies")
                ])
            ])
        ], className="mt-3")
    ])

    return component


# Callback imports handled in main app.py
from dash import Input, Output, State, callback


@callback(
    Output("genie-input", "value", allow_duplicate=True),
    Input("suggestion-1", "n_clicks"),
    Input("suggestion-2", "n_clicks"),
    Input("suggestion-3", "n_clicks"),
    prevent_initial_call=True
)
def populate_suggestion(click1, click2, click3):
    """Populate input with suggested question"""
    from dash import ctx

    if not ctx.triggered_id:
        return ""

    suggestions = {
        "suggestion-1": "What controls overlap between FRC and SOC2?",
        "suggestion-2": "Show PCI requirements for payment processing",
        "suggestion-3": "What evidence is needed for access control?"
    }

    return suggestions.get(ctx.triggered_id, "")


@callback(
    Output("genie-input", "value"),
    Input("genie-clear-btn", "n_clicks"),
    prevent_initial_call=True
)
def clear_input(n_clicks):
    """Clear the input field"""
    return ""
