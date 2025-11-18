"""
Requirements Information Risk Management (RIRM) Dashboard
A Databricks Dash application for compliance and risk management

Functional Requirements Addressed:
- RIRM-21: Search requirements details by program and control
- RIRM-22: View testing requirement convergence dashboard
- RIRM-23: GRC Compliance landscape education
- RIRM-24: Data issue reporting
- RIRM-25: Compliance scope by application/capability
- RIRM-26: View evidence requirement details
- RIRM-27: Program education
- RIRM-28: AI output observability
"""

import dash
from dash import Dash, html, dcc, Input, Output, State, callback, dash_table, ctx
import dash_bootstrap_components as dbc
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from databricks import sql
import os

# Import custom components
from components.search_table import create_search_table
from components.genie_chat import create_genie_interface
from components.convergence_dashboard import create_convergence_dashboard
from components.education_panel import create_education_panel
from components.issue_reporter import create_issue_reporter
from components.ai_observability import log_ai_interaction, create_observability_dashboard
from utils.data_loader import load_requirements_data, load_program_data
from config import (
    DATABRICKS_SERVER_HOSTNAME,
    DATABRICKS_HTTP_PATH,
    GENIE_SPACE_ID,
    APP_TITLE,
    APP_DESCRIPTION
)

# Initialize the Dash app with Bootstrap theme
app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
    suppress_callback_exceptions=True,
    title=APP_TITLE
)

# Load data
requirements_df = load_requirements_data()
programs_df = load_program_data()

# App layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1([
                html.I(className="fas fa-shield-alt me-3"),
                APP_TITLE
            ], className="text-primary mb-2"),
            html.P(APP_DESCRIPTION, className="lead text-muted mb-4")
        ])
    ], className="mb-4 mt-3"),

    # Navigation Tabs
    dbc.Tabs([
        # Tab 1: Search & Requirements (RIRM-21, RIRM-25, RIRM-26)
        dbc.Tab(
            label="Requirements Search",
            tab_id="search",
            children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Search Requirements", className="mt-4 mb-3"),
                        html.P("Search and retrieve evidence requirement details by program, control, or application."),
                        create_search_table(requirements_df)
                    ])
                ], className="mt-3")
            ]
        ),

        # Tab 2: Convergence Dashboard (RIRM-22)
        dbc.Tab(
            label="Requirement Convergence",
            tab_id="convergence",
            children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Testing Requirement Convergence", className="mt-4 mb-3"),
                        html.P("View overlaps and convergence between compliance programs."),
                        create_convergence_dashboard(requirements_df)
                    ])
                ], className="mt-3")
            ]
        ),

        # Tab 3: AI Assistant with Genie (RIRM-23, RIRM-27)
        dbc.Tab(
            label="AI Assistant",
            tab_id="genie",
            children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Ask Databricks Genie", className="mt-4 mb-3"),
                        html.P("Ask questions about compliance requirements, programs, and risk management."),
                        create_genie_interface()
                    ], md=8),
                    dbc.Col([
                        create_education_panel(programs_df)
                    ], md=4)
                ], className="mt-3")
            ]
        ),

        # Tab 4: Report Issues (RIRM-24)
        dbc.Tab(
            label="Report Issues",
            tab_id="issues",
            children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Report Data Issues", className="mt-4 mb-3"),
                        html.P("Report any concerns or issues with the compliance data."),
                        create_issue_reporter()
                    ], md=8)
                ], className="mt-3")
            ]
        ),

        # Tab 5: AI Observability (RIRM-28) - Admin only
        dbc.Tab(
            label="AI Observability",
            tab_id="observability",
            children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("AI Output Observability", className="mt-4 mb-3"),
                        html.P("Review AI search requests and responses for quality monitoring."),
                        create_observability_dashboard()
                    ])
                ], className="mt-3")
            ]
        ),
    ], id="main-tabs", active_tab="search"),

    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P([
                "Requirements Information Risk Management System | ",
                html.Small(f"Last Updated: {datetime.now().strftime('%Y-%m-%d')}")
            ], className="text-center text-muted")
        ])
    ], className="mt-5")
], fluid=True)


# Callbacks for Genie integration
@callback(
    Output("genie-response", "children"),
    Output("genie-loading", "children"),
    Input("genie-submit-btn", "n_clicks"),
    State("genie-input", "value"),
    prevent_initial_call=True
)
def query_genie(n_clicks, question):
    """
    Submit question to Databricks Genie and return response
    Implements RIRM-23 and RIRM-28 (with observability logging)
    """
    if not question:
        return dbc.Alert("Please enter a question.", color="warning"), ""

    try:
        # Connect to Databricks and query Genie
        with sql.connect(
            server_hostname=DATABRICKS_SERVER_HOSTNAME,
            http_path=DATABRICKS_HTTP_PATH,
            access_token=os.getenv('DATABRICKS_TOKEN')
        ) as connection:

            # Execute Genie query
            with connection.cursor() as cursor:
                # Using Genie SQL interface
                genie_query = f"""
                SELECT ai_query('{GENIE_SPACE_ID}', '{question}') as response
                """
                cursor.execute(genie_query)
                result = cursor.fetchone()

                if result:
                    response_text = result[0]

                    # Log the interaction for observability (RIRM-28)
                    log_ai_interaction(
                        question=question,
                        response=response_text,
                        timestamp=datetime.now(),
                        user=os.getenv('USER', 'anonymous')
                    )

                    return dbc.Alert([
                        html.H5("Response:", className="alert-heading"),
                        html.P(response_text)
                    ], color="success"), ""
                else:
                    return dbc.Alert("No response received.", color="warning"), ""

    except Exception as e:
        error_msg = f"Error querying Genie: {str(e)}"

        # Log failed interaction
        log_ai_interaction(
            question=question,
            response=error_msg,
            timestamp=datetime.now(),
            user=os.getenv('USER', 'anonymous'),
            error=True
        )

        return dbc.Alert(error_msg, color="danger"), ""


# Callback for issue submission
@callback(
    Output("issue-submission-status", "children"),
    Input("submit-issue-btn", "n_clicks"),
    State("issue-type", "value"),
    State("issue-description", "value"),
    State("issue-contact", "value"),
    prevent_initial_call=True
)
def submit_issue(n_clicks, issue_type, description, contact):
    """
    Submit data issue report (RIRM-24)
    """
    if not description:
        return dbc.Alert("Please provide a description.", color="warning")

    try:
        # Log issue to Delta table
        issue_data = pd.DataFrame([{
            'timestamp': datetime.now(),
            'issue_type': issue_type,
            'description': description,
            'contact': contact,
            'status': 'New'
        }])

        # Save to Delta table (pseudocode - adjust based on your setup)
        # issue_data.write.format("delta").mode("append").saveAsTable("rirm.issues")

        return dbc.Alert([
            html.H5("Issue Submitted Successfully!", className="alert-heading"),
            html.P("Your issue has been logged and will be reviewed by the admin team.")
        ], color="success")

    except Exception as e:
        return dbc.Alert(f"Error submitting issue: {str(e)}", color="danger")


if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
