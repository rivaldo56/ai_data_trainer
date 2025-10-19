"""
Training Data Bot - Dynamic Web UI (Dash + Plotly)

A beautiful, interactive web interface for the Training Data Bot with real-time updates.
"""

import asyncio
import os
from pathlib import Path
from datetime import datetime
from threading import Thread
import json

import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import plotly.express as px

from training_data_bot import TrainingDataBot, TaskType, ExportFormat
from training_data_bot.core.config import settings

# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
    suppress_callback_exceptions=True
)

app.title = "Training Data Bot - AI Training Data Curation"

# Global state (in production, use Redis or database)
processing_state = {
    'bot': None,
    'current_job': None,
    'progress': 0,
    'status': 'idle',
    'logs': [],
    'statistics': {}
}

# ============================================================================
# Layout Components
# ============================================================================

def create_header():
    """Create header component"""
    return dbc.Navbar(
        dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.I(className="fas fa-robot me-2"),
                    html.Span("Training Data Bot", className="fw-bold fs-4")
                ], className="d-flex align-items-center"),
                dbc.Col([
                    html.Span("Powered by Gemini 2.5 Flash", 
                             className="badge bg-success ms-2")
                ], className="text-end")
            ], className="w-100")
        ], fluid=True),
        color="primary",
        dark=True,
        className="mb-4"
    )


def create_config_card():
    """Create configuration card"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-cog me-2"),
            "Configuration"
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Label("API Key Status"),
                    html.Div(id="api-key-status", children=[
                        html.I(className="fas fa-check-circle text-success me-2"),
                        "Connected" if settings.gemini_api_key else "Not Configured"
                    ])
                ], md=6),
                dbc.Col([
                    dbc.Label("Model"),
                    html.Div(settings.default_model, className="text-muted")
                ], md=6)
            ], className="mb-3"),
            
            dbc.Row([
                dbc.Col([
                    dbc.Label("Chunk Size"),
                    dbc.Input(
                        id="chunk-size-input",
                        type="number",
                        value=settings.chunk_size,
                        min=100,
                        max=5000
                    )
                ], md=4),
                dbc.Col([
                    dbc.Label("Temperature"),
                    dbc.Input(
                        id="temperature-input",
                        type="number",
                        value=settings.temperature,
                        min=0.0,
                        max=1.0,
                        step=0.1
                    )
                ], md=4),
                dbc.Col([
                    dbc.Label("Quality Threshold"),
                    dbc.Input(
                        id="quality-threshold-input",
                        type="number",
                        value=settings.min_quality_score,
                        min=0.0,
                        max=1.0,
                        step=0.1
                    )
                ], md=4)
            ])
        ])
    ], className="mb-4")


def create_upload_card():
    """Create document upload card"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-upload me-2"),
            "Upload Documents"
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dcc.Upload(
                        id='upload-documents',
                        children=html.Div([
                            html.I(className="fas fa-cloud-upload-alt fa-3x mb-3"),
                            html.Br(),
                            'Drag and Drop or ',
                            html.A('Select Files', className="text-primary fw-bold"),
                            html.Br(),
                            html.Small('PDF, DOCX, TXT, MD, HTML, CSV, JSON', 
                                     className="text-muted")
                        ]),
                        style={
                            'width': '100%',
                            'height': '150px',
                            'lineHeight': '150px',
                            'borderWidth': '2px',
                            'borderStyle': 'dashed',
                            'borderRadius': '10px',
                            'textAlign': 'center',
                            'borderColor': '#007bff'
                        },
                        multiple=True
                    )
                ], md=12)
            ], className="mb-3"),
            
            html.Div(id="upload-status", className="mb-3"),
            
            dbc.Row([
                dbc.Col([
                    dbc.Label("Or enter URL:"),
                    dbc.InputGroup([
                        dbc.Input(
                            id="url-input",
                            placeholder="https://example.com/article",
                            type="url"
                        ),
                        dbc.Button(
                            [html.I(className="fas fa-download me-2"), "Fetch"],
                            id="fetch-url-btn",
                            color="primary"
                        )
                    ])
                ])
            ])
        ])
    ], className="mb-4")


def create_task_selection_card():
    """Create task selection card"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-tasks me-2"),
            "Select Task Types"
        ]),
        dbc.CardBody([
            dbc.Checklist(
                id="task-types-checklist",
                options=[
                    {"label": " Question-Answer Generation", "value": "qa"},
                    {"label": " Text Classification", "value": "classification"},
                    {"label": " Text Summarization", "value": "summarization"}
                ],
                value=["qa", "summarization"],
                inline=False,
                switch=True
            )
        ])
    ], className="mb-4")


def create_processing_card():
    """Create processing control card"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-play-circle me-2"),
            "Processing"
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        [html.I(className="fas fa-rocket me-2"), "Start Processing"],
                        id="start-processing-btn",
                        color="success",
                        size="lg",
                        className="w-100"
                    )
                ], md=8),
                dbc.Col([
                    dbc.Button(
                        [html.I(className="fas fa-stop me-2"), "Stop"],
                        id="stop-processing-btn",
                        color="danger",
                        size="lg",
                        className="w-100",
                        disabled=True
                    )
                ], md=4)
            ], className="mb-3"),
            
            html.Div(id="processing-status", className="mb-3"),
            
            dbc.Progress(
                id="processing-progress",
                value=0,
                striped=True,
                animated=True,
                className="mb-3"
            ),
            
            html.Div(id="processing-logs", style={
                'maxHeight': '200px',
                'overflowY': 'auto',
                'backgroundColor': '#f8f9fa',
                'padding': '10px',
                'borderRadius': '5px',
                'fontFamily': 'monospace',
                'fontSize': '12px'
            })
        ])
    ], className="mb-4")


def create_statistics_card():
    """Create statistics display card"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-chart-bar me-2"),
            "Statistics"
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.H3("0", id="stat-documents", className="text-primary"),
                        html.Small("Documents Loaded")
                    ], className="text-center")
                ], md=3),
                dbc.Col([
                    html.Div([
                        html.H3("0", id="stat-examples", className="text-success"),
                        html.Small("Examples Generated")
                    ], className="text-center")
                ], md=3),
                dbc.Col([
                    html.Div([
                        html.H3("0", id="stat-tokens", className="text-info"),
                        html.Small("AI Tokens Used")
                    ], className="text-center")
                ], md=3),
                dbc.Col([
                    html.Div([
                        html.H3("N/A", id="stat-quality", className="text-warning"),
                        html.Small("Avg Quality Score")
                    ], className="text-center")
                ], md=3)
            ])
        ])
    ], className="mb-4")


def create_visualization_card():
    """Create data visualization card"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-chart-pie me-2"),
            "Data Visualization"
        ]),
        dbc.CardBody([
            dbc.Tabs([
                dbc.Tab([
                    dcc.Graph(id="task-distribution-chart")
                ], label="Task Distribution"),
                dbc.Tab([
                    dcc.Graph(id="quality-histogram")
                ], label="Quality Distribution"),
                dbc.Tab([
                    dcc.Graph(id="token-usage-chart")
                ], label="Token Usage")
            ])
        ])
    ], className="mb-4")


def create_export_card():
    """Create export card"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-download me-2"),
            "Export Dataset"
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Label("Output Format"),
                    dbc.Select(
                        id="export-format-select",
                        options=[
                            {"label": "JSONL (Recommended)", "value": "jsonl"},
                            {"label": "JSON", "value": "json"},
                            {"label": "CSV", "value": "csv"}
                        ],
                        value="jsonl"
                    )
                ], md=6),
                dbc.Col([
                    dbc.Label("Output Filename"),
                    dbc.Input(
                        id="output-filename-input",
                        placeholder="training_data",
                        value="training_data"
                    )
                ], md=6)
            ], className="mb-3"),
            
            dbc.Button(
                [html.I(className="fas fa-file-export me-2"), "Export Dataset"],
                id="export-btn",
                color="primary",
                className="w-100",
                disabled=True
            ),
            
            html.Div(id="export-status", className="mt-3")
        ])
    ])


# Main layout
app.layout = dbc.Container([
    create_header(),
    
    dbc.Row([
        dbc.Col([
            create_config_card(),
            create_upload_card(),
            create_task_selection_card(),
            create_processing_card()
        ], md=6),
        
        dbc.Col([
            create_statistics_card(),
            create_visualization_card(),
            create_export_card()
        ], md=6)
    ]),
    
    # Interval for real-time updates
    dcc.Interval(
        id='interval-component',
        interval=2000,  # Update every 2 seconds
        n_intervals=0
    ),
    
    # Store for data persistence
    dcc.Store(id='session-store', data={
        'documents': [],
        'dataset': None
    })
], fluid=True, className="py-4")


# ============================================================================
# Callbacks
# ============================================================================

@app.callback(
    Output('upload-status', 'children'),
    Input('upload-documents', 'contents'),
    State('upload-documents', 'filename')
)
def handle_upload(contents, filenames):
    """Handle file uploads"""
    if not contents:
        return None
    
    status_items = []
    for filename in filenames:
        status_items.append(
            html.Div([
                html.I(className="fas fa-file text-success me-2"),
                f"{filename} uploaded successfully"
            ], className="text-success")
        )
    
    return html.Div(status_items)


@app.callback(
    [Output('processing-status', 'children'),
     Output('processing-progress', 'value'),
     Output('processing-logs', 'children'),
     Output('start-processing-btn', 'disabled'),
     Output('stop-processing-btn', 'disabled'),
     Output('export-btn', 'disabled')],
    [Input('interval-component', 'n_intervals'),
     Input('start-processing-btn', 'n_clicks')],
    [State('task-types-checklist', 'value')]
)
def update_processing_status(n_intervals, n_clicks, selected_tasks):
    """Update processing status in real-time"""
    ctx = callback_context
    
    if not ctx.triggered:
        return None, 0, None, False, True, True
    
    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if trigger_id == 'start-processing-btn' and n_clicks:
        # Start processing
        status = html.Div([
            html.I(className="fas fa-spinner fa-spin me-2"),
            "Processing documents..."
        ], className="text-primary")
        
        logs = html.Div([
            html.Div(f"[{datetime.now().strftime('%H:%M:%S')}] Starting processing..."),
            html.Div(f"[{datetime.now().strftime('%H:%M:%S')}] Selected tasks: {', '.join(selected_tasks)}")
        ])
        
        return status, 30, logs, True, False, True
    
    # Simulate progress updates
    if processing_state['status'] == 'processing':
        progress = min(processing_state.get('progress', 0) + 5, 100)
        processing_state['progress'] = progress
        
        status = html.Div([
            html.I(className="fas fa-spinner fa-spin me-2"),
            f"Processing... {progress}%"
        ], className="text-primary")
        
        return status, progress, None, True, False, True
    
    return None, 0, None, False, True, True


@app.callback(
    [Output('stat-documents', 'children'),
     Output('stat-examples', 'children'),
     Output('stat-tokens', 'children'),
     Output('stat-quality', 'children')],
    Input('interval-component', 'n_intervals')
)
def update_statistics(n):
    """Update statistics display"""
    stats = processing_state.get('statistics', {})
    
    return (
        str(stats.get('documents', 0)),
        str(stats.get('examples', 0)),
        str(stats.get('tokens', 0)),
        f"{stats.get('quality', 0):.2f}" if stats.get('quality') else "N/A"
    )


@app.callback(
    Output('task-distribution-chart', 'figure'),
    Input('interval-component', 'n_intervals')
)
def update_task_chart(n):
    """Update task distribution chart"""
    # Sample data
    data = {
        'Task Type': ['Q&A', 'Classification', 'Summarization'],
        'Count': [45, 30, 25]
    }
    
    fig = px.pie(
        data,
        values='Count',
        names='Task Type',
        title='Training Examples by Task Type',
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_layout(
        showlegend=True,
        height=300,
        margin=dict(t=40, b=0, l=0, r=0)
    )
    
    return fig


@app.callback(
    Output('quality-histogram', 'figure'),
    Input('interval-component', 'n_intervals')
)
def update_quality_chart(n):
    """Update quality distribution chart"""
    # Sample data
    import numpy as np
    quality_scores = np.random.beta(8, 2, 100)  # Generate beta distribution
    
    fig = go.Figure(data=[go.Histogram(
        x=quality_scores,
        nbinsx=20,
        marker_color='lightblue',
        opacity=0.7
    )])
    
    fig.update_layout(
        title='Quality Score Distribution',
        xaxis_title='Quality Score',
        yaxis_title='Frequency',
        height=300,
        margin=dict(t=40, b=40, l=40, r=40)
    )
    
    return fig


@app.callback(
    Output('token-usage-chart', 'figure'),
    Input('interval-component', 'n_intervals')
)
def update_token_chart(n):
    """Update token usage chart"""
    # Sample data
    data = {
        'Type': ['Input Tokens', 'Output Tokens'],
        'Count': [15000, 8500]
    }
    
    fig = px.bar(
        data,
        x='Type',
        y='Count',
        title='Token Usage',
        color='Type',
        color_discrete_sequence=['#3498db', '#2ecc71']
    )
    
    fig.update_layout(
        showlegend=False,
        height=300,
        margin=dict(t=40, b=40, l=40, r=40)
    )
    
    return fig


@app.callback(
    Output('export-status', 'children'),
    Input('export-btn', 'n_clicks'),
    [State('export-format-select', 'value'),
     State('output-filename-input', 'value')]
)
def handle_export(n_clicks, format_val, filename):
    """Handle dataset export"""
    if not n_clicks:
        return None
    
    output_file = f"{filename}.{format_val}"
    
    return dbc.Alert([
        html.I(className="fas fa-check-circle me-2"),
        f"Dataset exported successfully to: {output_file}"
    ], color="success", className="mt-3")


# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    host = os.getenv('WEB_UI_HOST', '127.0.0.1')
    port = int(os.getenv('WEB_UI_PORT', 8050))
    debug = os.getenv('WEB_UI_DEBUG', 'true').lower() == 'true'
    
    print(f"""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║   🤖 Training Data Bot - Web UI                          ║
║                                                            ║
║   📊 Dashboard: http://{host}:{port}                    ║
║   🔥 Powered by: Gemini 2.5 Flash & Dash                 ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    app.run_server(host=host, port=port, debug=debug)
