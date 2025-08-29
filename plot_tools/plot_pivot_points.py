# import standard libraries
#################################################################
import numpy as np
from scipy.interpolate import interp1d
import plotly.graph_objects as go
import pandas as pd


# import sandbox tools
#################################################################
from gf_sandbox_client.sbc import Sbc

# import personal libraries
#################################################################
from AXUV_crash_categorization.detect_features.detect_pivot_points import detect_J_psibar_pivot_points_singleshot


def plot_pivot_psibar_points_over_time(shot, column='Javg', sbc=Sbc()):
    J_pivots, psibar_pivots, times_pivots, smoothed_curve, fine_time = detect_J_psibar_pivot_points_singleshot(shot, sbc=sbc)
    
    
    
    # make the 
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=fine_time,
        y=smoothed_curve,
        mode='lines',
        name='Raw pivot Positions',
        line=dict(color='black')# Optional: Customize line style
    ))
    
    fig.add_trace(go.Scatter(
        x=times_pivots,
        y=psibar_pivots,
        mode='markers',
        name='Raw pivot Positions',
        marker=dict(color='red')# Optional: Customize line style
    ))
    
    # Update layout for better visualization
    fig.update_layout(
        title=f'Psibar of Identified Pivot Point Over Time<br>Shot {shot}',
        yaxis_title=f'Psibar',
        xaxis_title='Time [s]',
        showlegend=True
    )
    
    fig.show()
            
    return