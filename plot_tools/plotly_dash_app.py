import dash
from dash import dcc, html
import plotly.graph_objects as go
from dash.dependencies import Input, Output
import webbrowser
import threading

def create_opacity_dash_app(fig, port):
    # Create Dash app
    app = dash.Dash(__name__)

    app.layout = html.Div([
        dcc.Graph(
            id="line-plot",
            figure=fig,
            config={'displayModeBar': False},
            hoverData=None  # <-- Add this line
        )
    ])

    @app.callback(
        Output("line-plot", "figure"),
        [Input("line-plot", "hoverdata")]
    )
    def update_opacity(hover_data):
        new_fig = fig  # Use the original figure
        hovered_name = None

        # Extract hovered line index
        if hover_data and "points" in hover_data:
            hovered_name = hover_data["points"][0]["curveNumber"]

        # Modify figure's trace opacities
        for i, trace in enumerate(new_fig.data):
            trace.opacity = 1 if i == hovered_name else 0.2 if hovered_name is not None else 0.6

        return new_fig

    url = f"http://127.0.0.1:{port}"

    # Open the browser after the server starts
    threading.Timer(1.25, lambda: webbrowser.open(url)).start()

    # Run the server
    app.run(debug=True, port=port)
    return
