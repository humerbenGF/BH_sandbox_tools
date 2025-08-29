# import standard libraries
###################################################################################################
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import matplotlib.pyplot as plt
from matplotlib import colormaps
from scipy.stats import norm


# import sandbox client
###################################################################################################
from gf_sandbox_client.sbc import Sbc

# import personal files
###################################################################################################
from data_loaders.load_crash_data import load_crash_data
import processing_tools.turn_time_to_crash_phase as time_to_phase



def plot_column_over_phase(shots, column, t_lims=[0, 1000], psibar=0, sbc=Sbc()):
    # unpack time limits
    t_min, t_max = t_lims[0], t_lims[1]
    
    # get the list of allowable columns and check column against it
    allowed_columns = list(sbc.column.list(asset='reconstruction'))
    allowed_special_columns = list(sbc.column.list(asset='reconstruction_profile'))
    if column not in allowed_columns and column not in allowed_special_columns:
        print(f"column={column} is an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")
        return
    
    # prepare and unpack crash data
    crash_df = load_crash_data(shots)
    
    # load and set up multishot dataframes
        # set up SBC and load data
    sbc.experiment.set("pi3b")
    if column in allowed_columns:
        df_multishot = sbc.get(asset="reconstruction", shot=shots, column=[column], criteria="statistic = mean OR statistic = sigma")
        df_multishot = df_multishot[(df_multishot.t >= t_min) & (df_multishot.t <= t_max)]
    else:
        df_multishot = sbc.get(asset="reconstruction_profile", shot=shots, column=[column], criteria="statistic = mean OR statistic = sigma")
        df_multishot = df_multishot[(df_multishot.t >= t_min) & (df_multishot.t <= t_max)]
        df_multishot = df_multishot[df_multishot.psibar == psibar]
    
    x_plotting = []
    y_plotting = []
    shots_plotting = []
    times_plotting = []
    
    for s in range(len(shots)):
        df = df_multishot[df_multishot['shot'] == shots[s]]
        df = df[df.statistic == 'mean']
        crash_df_ss = crash_df[crash_df.shot == shots[s]]
        lifetime = max(df.t+1/1000)
        # get times, li1, elong_lfs and plot
            # load scrambled arrays
        times = np.array(df.t)
        column_vals = np.array(df[column])
            # sort arrays
        times_ind = np.argsort(times)
        times = np.array([times[i] for i in times_ind])
        column_vals = np.array([column_vals[i] for i in times_ind])
        phases = np.array([time_to_phase.get_phase_from_time_singlepoint_crash(crash_df_ss, i) for i in times])
        
        if min(len(column_vals), len(times)) > 0:
            x_plotting.append(phases)
            y_plotting.append(column_vals)
            shots_plotting.append(shots[s])
            times_plotting.append(times)



    fig = go.Figure()

    for i in range(len(shots_plotting)):
        fig.add_trace(go.Scatter(
            x=x_plotting[i],
            y=y_plotting[i],
            # name=f"Shot: {shots_plotting[i]}",
            mode='lines',
            hovertext=[f"Shot: {shots_plotting[i]}, Time: {t*1000:.3f}ms" for t in times_plotting[i]],
            hoverinfo="x+y+text",
            line=dict(color='grey'),
            opacity=0.2,
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            x=x_plotting[i],
            y=y_plotting[i],
            name=f"Shot: {shots_plotting[i]}",
            mode='markers',
            hovertext=[f"Shot: {shots_plotting[i]}, Time: {t*1000:.3f}ms" for t in times_plotting[i]],
            hoverinfo="x+y+text",
            opacity=0.7
        ))
        
    fig.update_layout(
        title=dict(
            text=f"Plot of {column} over Phase<br>{len(shots)} Shots",  # Dynamic title
            x=0.5,  # Center title
            y=0.95,
            font=dict(size=28)
        ),
        xaxis_title=r"Phase",
        yaxis_title=f"{column}",  # Replace with actual column name if needed
        legend_title="Shot"
    )
        
    fig.show()
    return
    
    
    
    
def plot_dColumn_dPhase_over_phase(shots, column, t_lims=[0, 1000], psibar=0, sbc=Sbc()):
    # unpack time limits
    t_min, t_max = t_lims[0], t_lims[1]
    
    # get the list of allowable columns and check column against it
    allowed_columns = list(sbc.column.list(asset='reconstruction'))
    allowed_special_columns = list(sbc.column.list(asset='reconstruction_profile'))
    if column not in allowed_columns and column not in allowed_special_columns:
        print(f"column={column} is an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")
        return
    
    # prepare and unpack crash data
    crash_df = load_crash_data(shots)
    
    # load and set up multishot dataframes
        # set up SBC and load data
    sbc.experiment.set("pi3b")
    if column in allowed_columns:
        df_multishot = sbc.get(asset="reconstruction", shot=shots, column=[column], criteria="statistic = mean OR statistic = sigma")
        df_multishot = df_multishot[(df_multishot.t >= t_min) & (df_multishot.t <= t_max)]
    else:
        df_multishot = sbc.get(asset="reconstruction_profile", shot=shots, column=[column], criteria="statistic = mean OR statistic = sigma")
        df_multishot = df_multishot[(df_multishot.t >= t_min) & (df_multishot.t <= t_max)]
        df_multishot = df_multishot[df_multishot.psibar == psibar]
    
    x_plotting = []
    y_plotting = []
    shots_plotting = []
    times_plotting = []
    
    for s in range(len(shots)):
        df = df_multishot[df_multishot['shot'] == shots[s]]
        df = df[df.statistic == 'mean']
        crash_df_ss = crash_df[crash_df.shot == shots[s]]
        lifetime = max(df.t+1/1000)
        df = df[(df.t >= t_min) & (df.t <= t_max)]
        # get times, li1, elong_lfs and plot
            # load scrambled arrays
        times = np.array(df.t)
        column_vals = np.array(df[column])
            # sort arrays
        times_ind = np.argsort(times)
        times = np.array([times[i] for i in times_ind])
        column_vals = np.array([column_vals[i] for i in times_ind])
            # get phases
        phases = np.array([time_to_phase.get_phase_from_time_singlepoint_crash(crash_df_ss, i, lifetime) for i in times])
        
        d_phases = np.array([(phases[i]+phases[i+1])/2 for i in range(len(times)-1)])
        d_times = np.array([(times[i]+times[i+1])/2 for i in range(len(times)-1)])
        d_column_vals = np.array([(column_vals[i+1]-column_vals[i])/(phases[i+1]-phases[i]) for i in range(len(times)-1)])
                
        if min(len(d_column_vals), len(times)) > 0:
            x_plotting.append(d_phases)
            y_plotting.append(d_column_vals)
            shots_plotting.append(shots[s])
            times_plotting.append(d_times)



    fig = go.Figure()

    for i in range(len(shots_plotting)):
        fig.add_trace(go.Scatter(
            x=x_plotting[i],
            y=y_plotting[i],
            # name=f"Shot: {shots_plotting[i]}",
            mode='lines',
            hovertext=[f"Shot: {shots_plotting[i]}, Time: {t*1000:.3f}ms" for t in times_plotting[i]],
            hoverinfo="x+y+text",
            line=dict(color='grey'),
            opacity=0.2,
            showlegend=False
        ))
        
        
        fig.add_trace(go.Scatter(
            x=x_plotting[i],
            y=y_plotting[i],
            name=f"Shot: {shots_plotting[i]}",
            mode='markers',
            hovertext=[f"Shot: {shots_plotting[i]}, Time: {t*1000:.3f}ms" for t in times_plotting[i]],
            hoverinfo="x+y+text",
            opacity=0.7
        ))
        
    fig.update_layout(
        title=dict(
            text=f"Plot of d({column})_dPhase over Phase<br>{len(shots)} Shots",  # Dynamic title
            x=0.5,
            y=0.95,
            font=dict(size=28)
        ),
        xaxis_title=r"Phase",
        yaxis_title=f"d({column})_dPhase",  # Replace with actual column name if needed
        legend_title="Shot"
    )
    
    fig.show()