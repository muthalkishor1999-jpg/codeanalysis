import dash
from dash import dcc, html, Input, Output, State, callback
import dash_bootstrap_components as dbc
import os
import ast

# --- Import Analysis Modules ---
# These imports will trigger the model loading when the app starts.
# This can take a long time and consume a lot of memory.
print("Loading analysis models...")
import analyzer
import codebert_summarizer
import graphcodebert_analyzer
import unixcoder_processor
import codereviewer_suggester
import codeexecutor_predictor
import longcoder_handler
print("Models loaded successfully.")

# --- Initialize the Dash app ---
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)

# --- Helper Functions ---
def build_file_tree(path):
    """Recursively build a file tree for the given path."""
    items = []
    for item in sorted(os.listdir(path)):
        item_path = os.path.join(path, item)
        if item.startswith('.') or item == '__pycache__':
            continue
        if os.path.isdir(item_path):
            items.append(
                html.Details([
                    html.Summary(item, className="font-weight-bold"),
                    html.Div(build_file_tree(item_path))
                ], open=False)
            )
        elif item.endswith(".py"):
            items.append(
                html.A(item, href="#", id={"type": "file-link", "path": item_path}, className="d-block ml-3")
            )
    return items

def build_ast_tree(node):
    """Recursively build a displayable tree from an AST node."""
    if not isinstance(node, ast.AST):
        return html.Li(str(node))

    node_name = type(node).__name__
    children = []
    for field, value in ast.iter_fields(node):
        if isinstance(value, list):
            if value:
                children.append(html.Li([f"{field}:", html.Ul([build_ast_tree(v) for v in value])]))
        elif isinstance(value, ast.AST):
            children.append(html.Li([f"{field}:", html.Ul([build_ast_tree(value)])]))
        elif value is not None:
             children.append(html.Li(f"{field}: {value}"))

    return html.Details([html.Summary(node_name), html.Ul(children)], open=False)


# --- App Layout ---
app.layout = dbc.Container(
    [
        dcc.Store(id='selected-file-store'),
        dcc.Store(id='file-content-store'),

        dbc.Row(
            dbc.Col(html.H1("Comprehensive Codebase Analyzer", className="text-center my-4"), width=12)
        ),
        dbc.Row([
            dbc.Col([
                dbc.Input(id="path-input", placeholder="Enter absolute path to codebase...", type="text", className="mb-2"),
                dbc.Button("Load Codebase", id="load-button", color="primary", n_clicks=0, className="w-100"),
            ], width=3),
            dbc.Col(
                dbc.Alert("Enter the absolute path to a local Python project directory and click 'Load Codebase'.", color="info"),
                width=9
            )
        ]),
        html.Hr(),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.H4("File Navigator"),
                        dcc.Loading(
                            id="loading-file-tree",
                            children=[html.Div(id="file-tree")],
                            type="default"
                        )
                    ],
                    width=3,
                    style={"height": "70vh", "overflowY": "auto", "borderRight": "1px solid #ddd"},
                ),
                dbc.Col(
                    [
                        dbc.Tabs(
                            [
                                dbc.Tab(label="Code Viewer", tab_id="code-viewer"),
                                dbc.Tab(label="CodeBERT Summary", tab_id="summary"),
                                dbc.Tab(label="CodeReviewer Suggestions", tab_id="review"),
                                dbc.Tab(label="CodeExecutor Prediction", tab_id="execution"),
                                dbc.Tab(label="AST Explorer", tab_id="ast-explorer"),
                                dbc.Tab(label="GraphCodeBERT Analysis", tab_id="graph-analysis"),
                                dbc.Tab(label="UniXcoder Completion", tab_id="completion"),
                                dbc.Tab(label="LongCoder Handler", tab_id="long-code"),
                            ],
                            id="tabs",
                            active_tab="code-viewer",
                        ),
                        dcc.Loading(
                             id="loading-tab-content",
                             children=[html.Div(id="tab-content", className="p-4", style={"height": "65vh", "overflowY": "auto"})],
                             type="default"
                        )
                    ],
                    width=9,
                ),
            ]
        ),
    ],
    fluid=True,
)

# --- Callbacks ---

@callback(
    Output("file-tree", "children"),
    Input("load-button", "n_clicks"),
    State("path-input", "value")
)
def update_file_tree(n_clicks, path):
    if n_clicks > 0 and path and os.path.isdir(path):
        return build_file_tree(path)
    return "Please provide a valid directory path and click load."

@callback(
    [Output('selected-file-store', 'data'), Output('file-content-store', 'data')],
    Input({"type": "file-link", "path": dash.dependencies.ALL}, "n_clicks"),
    State({"type": "file-link", "path": dash.dependencies.ALL}, "id"),
    prevent_initial_call=True
)
def store_selected_file(n_clicks, ids):
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update, dash.no_update

    clicked_id = ctx.triggered[0]['prop_id'].split('.')[0]
    # The id is a JSON string, so we need to parse it
    import json
    path = json.loads(clicked_id)['path']

    if not path or not os.path.exists(path):
        return dash.no_update, dash.no_update

    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        return {'path': path}, {'content': content}
    except Exception as e:
        return {'path': path}, {'content': f"Error reading file: {e}"}

@callback(
    Output("tab-content", "children"),
    Input("tabs", "active_tab"),
    Input('file-content-store', 'data')
)
def render_tab_content(active_tab, data):
    if not data or 'content' not in data:
        return "Select a file from the navigator to see its analysis."

    code = data['content']
    if code.startswith("Error reading file"):
        return dbc.Alert(code, color="danger")

    if active_tab == "code-viewer":
        return dcc.Markdown(f'```python\n{code}\n```')

    elif active_tab == "summary":
        summary = codebert_summarizer.summarize(code)
        return html.Div([html.H5("CodeBERT Summary"), html.P(summary)])

    elif active_tab == "review":
        suggestions = codereviewer_suggester.review(code)
        return html.Div([html.H5("CodeReviewer Suggestions"), dcc.Markdown(suggestions)])

    elif active_tab == "execution":
        prediction = codeexecutor_predictor.predict(code)
        return html.Div([html.H5("CodeExecutor Prediction"), dcc.Markdown(f"```\n{prediction}\n```")])

    elif active_tab == "ast-explorer":
        tree = analyzer.get_ast_node(code)
        if isinstance(tree, str): # Error case
            return dbc.Alert(tree, color="warning")
        ast_view = build_ast_tree(tree)
        return html.Div([html.H5("Abstract Syntax Tree Explorer"), ast_view])

    elif active_tab == "graph-analysis":
        analysis = graphcodebert_analyzer.analyze(code)
        return html.Div([
            html.H5("GraphCodeBERT Analysis"),
            html.P("This model is great for understanding code structure and data flow. Below is a semantic embedding vector generated for the code, which can be used for tasks like code search or clone detection."),
            html.Pre(analysis)
        ])

    elif active_tab == "completion":
        completion = unixcoder_processor.complete(code)
        return html.Div([
            html.H5("UniXcoder Completion Suggestion"),
            dcc.Markdown(f'```python\n{completion}\n```')
        ])

    elif active_tab == "long-code":
        summary = longcoder_handler.handle_long_code(code)
        return html.Div([
            html.H5("LongCoder High-Level Summary"),
            html.P(summary)
        ])

    return f"Tab {active_tab} selected."


if __name__ == "__main__":
    # Setting dev_tools_hot_reload to False is important
    # to prevent re-running the model loading on every code change.
    app.run_server(debug=True, dev_tools_hot_reload=False)