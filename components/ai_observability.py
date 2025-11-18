"""
AI Observability Dashboard Component
Implements RIRM-28 - AI output observability for admin team
"""

from dash import html, dcc, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime
import json
from config import AI_LOG_TABLE


def log_ai_interaction(question: str, response: str, timestamp: datetime, user: str, error: bool = False):
    """
    Log AI interactions to Delta table for observability

    Args:
        question: User's input question
        response: AI's response
        timestamp: Timestamp of interaction
        user: Username/email of requester
        error: Whether the interaction resulted in an error
    """
    try:
        interaction_data = pd.DataFrame([{
            'timestamp': timestamp,
            'user': user,
            'question': question,
            'response': response,
            'error': error,
            'question_length': len(question),
            'response_length': len(response),
            'session_id': None  # Could be enhanced with session tracking
        }])

        # In production, write to Delta table
        # interaction_data.write.format("delta").mode("append").saveAsTable(AI_LOG_TABLE)

        # For now, append to local CSV for demonstration
        try:
            existing = pd.read_csv('/tmp/ai_interactions.csv')
            combined = pd.concat([existing, interaction_data], ignore_index=True)
            combined.to_csv('/tmp/ai_interactions.csv', index=False)
        except FileNotFoundError:
            interaction_data.to_csv('/tmp/ai_interactions.csv', index=False)

    except Exception as e:
        print(f"Error logging AI interaction: {str(e)}")


def create_observability_dashboard():
    """
    Create dashboard for AI observability

    Features:
    - View all AI interactions
    - Filter by date, user, error status
    - Analyze question patterns
    - Track response quality metrics
    - Export for fine-tuning
    """

    component = html.Div([
        # Admin Notice
        dbc.Alert([
            html.I(className="fas fa-user-shield me-2"),
            html.Strong("Admin Only: "),
            "This dashboard is for reviewing AI interactions to improve response quality and fine-tune the system."
        ], color="warning", className="mb-4"),

        # Metrics Cards
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-comments fa-2x text-primary mb-2"),
                            html.H3(id='total-interactions', className="mb-0"),
                            html.P("Total Interactions", className="text-muted mb-0")
                        ], className="text-center")
                    ])
                ])
            ], md=3),
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-exclamation-triangle fa-2x text-danger mb-2"),
                            html.H3(id='error-count', className="mb-0"),
                            html.P("Errors", className="text-muted mb-0")
                        ], className="text-center")
                    ])
                ])
            ], md=3),
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-users fa-2x text-success mb-2"),
                            html.H3(id='unique-users', className="mb-0"),
                            html.P("Unique Users", className="text-muted mb-0")
                        ], className="text-center")
                    ])
                ])
            ], md=3),
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-clock fa-2x text-info mb-2"),
                            html.H3(id='avg-response-length', className="mb-0"),
                            html.P("Avg Response Chars", className="text-muted mb-0")
                        ], className="text-center")
                    ])
                ])
            ], md=3),
        ], className="mb-4"),

        # Filters
        dbc.Card([
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Date Range"),
                        dcc.DatePickerRange(
                            id='date-range-picker',
                            start_date_placeholder_text="Start Date",
                            end_date_placeholder_text="End Date",
                            className="mb-3"
                        )
                    ], md=4),
                    dbc.Col([
                        dbc.Label("Filter by User"),
                        dcc.Dropdown(
                            id='user-filter',
                            placeholder="All users...",
                            className="mb-3"
                        )
                    ], md=3),
                    dbc.Col([
                        dbc.Label("Status"),
                        dcc.Dropdown(
                            id='error-filter',
                            options=[
                                {'label': 'All', 'value': 'all'},
                                {'label': 'Success Only', 'value': 'success'},
                                {'label': 'Errors Only', 'value': 'error'}
                            ],
                            value='all',
                            clearable=False,
                            className="mb-3"
                        )
                    ], md=3),
                    dbc.Col([
                        dbc.Label("Actions"),
                        dbc.Button(
                            [html.I(className="fas fa-sync me-2"), "Refresh"],
                            id="refresh-observability",
                            color="primary",
                            className="w-100"
                        )
                    ], md=2)
                ])
            ])
        ], className="mb-4"),

        # Interactions Table
        dbc.Card([
            dbc.CardHeader("AI Interaction Log"),
            dbc.CardBody([
                html.Div(id='interactions-table-container')
            ])
        ], className="mb-4"),

        # Analytics
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Question Categories"),
                    dbc.CardBody([
                        dcc.Graph(id='question-categories-chart')
                    ])
                ])
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Interactions Over Time"),
                    dbc.CardBody([
                        dcc.Graph(id='interactions-timeline-chart')
                    ])
                ])
            ], md=6)
        ], className="mb-4"),

        # Export Options
        dbc.Card([
            dbc.CardHeader("Export for Fine-Tuning"),
            dbc.CardBody([
                html.P("Export AI interactions in format suitable for model fine-tuning and quality analysis."),
                dbc.Row([
                    dbc.Col([
                        dbc.Button(
                            [html.I(className="fas fa-file-csv me-2"), "Export as CSV"],
                            id="export-csv-btn",
                            color="success",
                            className="me-2"
                        ),
                        dbc.Button(
                            [html.I(className="fas fa-file-code me-2"), "Export as JSONL"],
                            id="export-jsonl-btn",
                            color="info"
                        )
                    ])
                ])
            ])
        ])
    ])

    return component


def load_ai_interactions():
    """Load AI interaction logs"""
    try:
        # In production, read from Delta table
        # df = spark.read.format("delta").table(AI_LOG_TABLE).toPandas()

        # For demonstration, read from local CSV
        df = pd.read_csv('/tmp/ai_interactions.csv')
        return df
    except FileNotFoundError:
        # Return empty DataFrame with expected schema
        return pd.DataFrame(columns=[
            'timestamp', 'user', 'question', 'response', 'error',
            'question_length', 'response_length', 'session_id'
        ])
    except Exception as e:
        print(f"Error loading interactions: {str(e)}")
        return pd.DataFrame()


# Callbacks for observability dashboard
from dash import Input, Output, callback


@callback(
    Output('total-interactions', 'children'),
    Output('error-count', 'children'),
    Output('unique-users', 'children'),
    Output('avg-response-length', 'children'),
    Output('interactions-table-container', 'children'),
    Input('refresh-observability', 'n_clicks'),
    Input('error-filter', 'value'),
    prevent_initial_call=False
)
def update_observability_dashboard(n_clicks, error_filter):
    """Update observability dashboard metrics and table"""
    df = load_ai_interactions()

    if df.empty:
        return "0", "0", "0", "0", dbc.Alert("No interaction data available yet.", color="info")

    # Apply error filter
    if error_filter == 'success':
        filtered_df = df[df['error'] == False]
    elif error_filter == 'error':
        filtered_df = df[df['error'] == True]
    else:
        filtered_df = df

    # Calculate metrics
    total = len(filtered_df)
    errors = len(filtered_df[filtered_df['error'] == True])
    unique_users = filtered_df['user'].nunique()
    avg_length = int(filtered_df['response_length'].mean()) if len(filtered_df) > 0 else 0

    # Create table
    table = dash_table.DataTable(
        columns=[
            {'name': 'Timestamp', 'id': 'timestamp'},
            {'name': 'User', 'id': 'user'},
            {'name': 'Question', 'id': 'question'},
            {'name': 'Response', 'id': 'response'},
            {'name': 'Error', 'id': 'error'},
        ],
        data=filtered_df.tail(50).to_dict('records'),
        page_size=10,
        style_table={'overflowX': 'auto'},
        style_cell={
            'textAlign': 'left',
            'padding': '10px',
            'minWidth': '100px',
            'maxWidth': '400px',
            'whiteSpace': 'normal',
            'height': 'auto',
        },
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold'
        },
        style_data_conditional=[
            {
                'if': {'filter_query': '{error} = true'},
                'backgroundColor': '#ffebee',
                'color': '#c62828'
            }
        ],
        tooltip_data=[
            {
                column: {'value': str(value), 'type': 'markdown'}
                for column, value in row.items()
            } for row in filtered_df.tail(50).to_dict('records')
        ],
        tooltip_duration=None
    )

    return str(total), str(errors), str(unique_users), str(avg_length), table
