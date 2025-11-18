"""
Data Issue Reporter Component
Implements RIRM-24 - Ability to report issues or concerns with data
"""

from dash import html, dcc
import dash_bootstrap_components as dbc
from config import ISSUE_TYPES


def create_issue_reporter():
    """
    Create data issue reporting interface

    Features:
    - Form for reporting data issues
    - Issue type categorization
    - Contact information capture
    - Submission tracking
    """

    component = html.Div([
        dbc.Card([
            dbc.CardHeader([
                html.H4([
                    html.I(className="fas fa-flag me-2"),
                    "Report a Data Issue"
                ])
            ]),
            dbc.CardBody([
                # Information Alert
                dbc.Alert([
                    html.I(className="fas fa-info-circle me-2"),
                    "Help us improve data quality! Report any inaccuracies, missing information, "
                    "or concerns you find in the compliance data."
                ], color="info", className="mb-4"),

                # Issue Report Form
                dbc.Form([
                    # Issue Type
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Issue Type *", html_for="issue-type"),
                            dcc.Dropdown(
                                id='issue-type',
                                options=ISSUE_TYPES,
                                placeholder="Select issue type...",
                                className="mb-3"
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Related Program (Optional)", html_for="issue-program"),
                            dcc.Dropdown(
                                id='issue-program',
                                options=[
                                    {'label': 'FRC', 'value': 'FRC'},
                                    {'label': 'SOC2', 'value': 'SOC2'},
                                    {'label': 'PCI', 'value': 'PCI'},
                                    {'label': 'All Programs', 'value': 'ALL'},
                                ],
                                placeholder="Select program...",
                                className="mb-3"
                            )
                        ], md=6)
                    ]),

                    # Issue Description
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Issue Description *", html_for="issue-description"),
                            dbc.Textarea(
                                id='issue-description',
                                placeholder="Describe the issue in detail. Include specific requirement IDs, "
                                           "control names, or application names if applicable...",
                                style={'minHeight': '150px'},
                                className="mb-3"
                            )
                        ])
                    ]),

                    # Affected Data
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Affected Requirement/Control ID (Optional)", html_for="issue-ref-id"),
                            dbc.Input(
                                id='issue-ref-id',
                                type="text",
                                placeholder="e.g., REQ-001, CTRL-FRC-001",
                                className="mb-3"
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Affected Application (Optional)", html_for="issue-application"),
                            dbc.Input(
                                id='issue-application',
                                type="text",
                                placeholder="e.g., Payment Gateway, User Management",
                                className="mb-3"
                            )
                        ], md=6)
                    ]),

                    # Contact Information
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Your Email *", html_for="issue-contact"),
                            dbc.Input(
                                id='issue-contact',
                                type="email",
                                placeholder="your.email@company.com",
                                className="mb-3"
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Priority", html_for="issue-priority"),
                            dcc.Dropdown(
                                id='issue-priority',
                                options=[
                                    {'label': 'Low - Minor issue', 'value': 'low'},
                                    {'label': 'Medium - Needs attention', 'value': 'medium'},
                                    {'label': 'High - Critical issue', 'value': 'high'}
                                ],
                                value='medium',
                                clearable=False,
                                className="mb-3"
                            )
                        ], md=6)
                    ]),

                    # Suggested Fix (Optional)
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Suggested Fix (Optional)", html_for="issue-suggestion"),
                            dbc.Textarea(
                                id='issue-suggestion',
                                placeholder="If you know what the correct information should be, please provide it here...",
                                style={'minHeight': '100px'},
                                className="mb-3"
                            )
                        ])
                    ]),

                    # Submit Button
                    dbc.Row([
                        dbc.Col([
                            dbc.Button(
                                [html.I(className="fas fa-paper-plane me-2"), "Submit Issue"],
                                id="submit-issue-btn",
                                color="primary",
                                size="lg",
                                className="w-100"
                            )
                        ], md=4)
                    ])
                ]),

                # Submission Status
                html.Div(id='issue-submission-status', className="mt-3")
            ])
        ], className="shadow"),

        # Recently Reported Issues (if user wants to see their submissions)
        dbc.Card([
            dbc.CardHeader("Common Issues & FAQs"),
            dbc.CardBody([
                dbc.Accordion([
                    dbc.AccordionItem([
                        html.P("Check the Control ID format. FRC controls should start with 'FRC-', "
                              "SOC2 with 'SOC2-', and PCI with 'PCI-'.")
                    ], title="How do I know if a Control ID is wrong?"),

                    dbc.AccordionItem([
                        html.P("If a requirement appears in multiple programs but with different descriptions, "
                              "report it as 'Incorrect Mapping'. Include both program names in your description.")
                    ], title="What if I see duplicate requirements?"),

                    dbc.AccordionItem([
                        html.P("Most issues are reviewed within 2-3 business days. Critical issues "
                              "(priority: high) are typically reviewed within 24 hours.")
                    ], title="How long does it take to review issues?"),

                    dbc.AccordionItem([
                        html.P("After submission, you'll receive a confirmation email. You can track "
                              "the status of your issue by contacting the admin team with your reference ID.")
                    ], title="How do I track my submitted issue?")
                ], start_collapsed=True)
            ])
        ], className="mt-4")
    ])

    return component
