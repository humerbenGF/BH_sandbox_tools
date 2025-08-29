# import standard libraries
###################################################################################################
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# import sandbox client
###################################################################################################
from gf_sandbox_client.sbc import Sbc

# import personal files
###################################################################################################
from data_loaders.load_crash_data import load_crash_data





###################################################################################################
###################################################################################################
###################################################################################################
# SINGLESHOT PLOTTING FUNCTIONS
###################################################################################################
###################################################################################################
###################################################################################################


# plot profiles over psibar
###################################################################################################
def plot_recon_singleshot_profiles_with_crashes(shot, column, t_min=0, t_max=1000, jupyter=False, sbc=Sbc()):
    # prepare and unpack crash data
    crash_df = load_crash_data(shot)
    
    sbc.experiment.set("pi3b")
    allowed_columns = list(sbc.column.list(asset='reconstruction_profile'))
    if column in allowed_columns:
        # load data and set min and max times
        df = sbc.get(asset="reconstruction_profile", shot=shot, column=[column], criteria="statistic = mean OR statistic = sigma")
        # trim times
        df = df[df['t'] >= t_min]
        df = df[df['t'] <= t_max]
        # separate into mean and errors
        df_err = df[df['statistic'] == 'sigma']
        df = df[df['statistic'] == 'mean']


        # find unique times
        t_vals = np.unique(df['t'])
        plotting_arrays_y = []
        plotting_errors_y = []
        plotting_arrays_x = []
        for t in t_vals:
            # get values for this specific time
            psibars = list(df[df["t"] == t]['psibar'])
            psibar_errors = list(df_err[df_err["t"] == t]['psibar'])
            column_vals = list(df[df['t'] == t][column])
            error_vals = list(df_err[df_err['t'] == t][column])
            sorted_psi_indices = np.argsort(psibars)
            sorted_psi_indices_errors = np.argsort(psibar_errors)
            psibar_plotting = [psibars[i] for i in sorted_psi_indices]
            column_val_plotting = [column_vals[i] for i in sorted_psi_indices]
            errors_plotting = [error_vals[i] for i in sorted_psi_indices_errors]
            plotting_arrays_x.append(psibar_plotting)
            plotting_arrays_y.append(column_val_plotting)
            plotting_errors_y.append(errors_plotting)

        # get colormap
        colormap = px.colors.sample_colorscale("Rainbow", [i / (len(t_vals) - 1) for i in range(len(t_vals))])
        if len(crash_df.t) > 1:
            colormap_crashes = px.colors.sample_colorscale("Jet", [i / (len(crash_df.t) - 1) for i in range(len(crash_df.t))])
        else:
            colormap_crashes = px.colors.sample_colorscale("Jet", [0])
        
        # Create a figure
        fig = go.Figure()
        
        # Add traces for each set of data
        plotted_crash_end_time_ind = -1
        for i in range(len(t_vals)):
            # if the last set of lines bracketed a crash, you don't need to fill this set in
            if i == plotted_crash_end_time_ind:
                continue
            
            # check if the current and next times bracket a crash
            if i < len(t_vals) - 1:
                is_crash, crash_ind, crash_start_time_ind, crash_end_time_ind = get_crash_index_bracket(crash_df, t_vals, i)
                if is_crash and crash_start_time_ind <= t_max and crash_end_time_ind >= t_min:
                    plotted_crash_end_time_ind = crash_end_time_ind
                    # add trace for before crash occurs
                    fig.add_trace(go.Scatter(
                        x=plotting_arrays_x[crash_start_time_ind], 
                        y=plotting_arrays_y[crash_start_time_ind],
                        error_y=dict(
                            type="data",  # Absolute error values
                            array=plotting_errors_y[crash_start_time_ind],  # Upper error
                            symmetric=True,  # Symmetric error bars
                        ),
                        mode='lines',
                        name=f"t={str(t_vals[crash_start_time_ind]*1000)[:4]}ms, BEFORE a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        line=dict(color=colormap_crashes[crash_ind], width=2, dash='dash'),
                        opacity=0.8,  # Similar to alpha in Matplotlib
                        hovertext=f"t={str(t_vals[crash_start_time_ind]*1000)[:4]}ms, BEFORE a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        hoverinfo='text'
                    ))
                    # add trace for after a crash occurs
                    fig.add_trace(go.Scatter(
                        x=plotting_arrays_x[crash_end_time_ind], 
                        y=plotting_arrays_y[crash_end_time_ind],
                        error_y=dict(
                            type="data",  # Absolute error values
                            array=plotting_errors_y[crash_end_time_ind],  # Upper error
                            symmetric=True,  # Symmetric error bars
                        ),
                        mode='lines',
                        name=f"t={str(t_vals[crash_end_time_ind]*1000)[:4]}ms, AFTER a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        line=dict(color=colormap_crashes[crash_ind], width=2, dash='solid'),
                        opacity=0.8,  # Similar to alpha in Matplotlib
                        hovertext=f"t={str(t_vals[crash_end_time_ind]*1000)[:4]}ms, AFTER a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        hoverinfo='text'
                    ))
                    continue
                    
                    
            fig.add_trace(go.Scatter(
                x=plotting_arrays_x[i], 
                y=plotting_arrays_y[i],
                mode='lines',
                name=f"t={str(t_vals[i]*1000)[:5]}",
                line=dict(color=colormap[i], width=2),
                opacity=0.2,  # Similar to alpha in Matplotlib
                hovertext=f"t={str(t_vals[i]*1000)[:5]}",
                hoverinfo='text',
                showlegend=False
            ))
        
        
        t_vals_ms = np.zeros(len(t_vals))
        for i in range(len(t_vals)):
            t_vals_ms[i] = t_vals[i]*1000
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode='markers', hoverinfo="none", showlegend=False,
            marker=dict(
                colorscale=colormap, cmin=min(t_vals_ms), cmax=max(t_vals_ms), color=t_vals_ms, showscale=True,
                colorbar=dict(title="Time [ms]", x=1.4)
            )
        ))
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {column} over psibar<br>Shot {shot}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=22)
            ),
            xaxis_title=r"Psibar",
            yaxis_title=column,  # Replace with actual column name if needed
            showlegend=True
        )
        
        if jupyter:
            fig.update_layout(
                width=900,  # Set figure width
                height=600,  # Set figure height
            )
            
        
        # Show the figure
        fig.show()
        
    else:
        print(f"column={column} is an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")


    return




# plot profiles over R
###################################################################################################
def plot_recon_singleshot_r_profiles_with_crashes(shot, column, t_min=0, t_max=1000, jupyter=False, sbc=Sbc()):
    # prepare and unpack crash data
    crash_df = load_crash_data(shot)
    
    sbc.experiment.set("pi3b")
    allowed_columns = list(sbc.column.list(asset='reconstruction_profile'))
    if column in allowed_columns:
        # load data and set min and max times
        df = sbc.get(asset="reconstruction_profile", shot=shot, column=[column, "Rmin", "Rmax"], criteria="statistic = mean OR statistic = sigma")
        # trim times
        df = df[df['t'] >= t_min]
        df = df[df['t'] <= t_max]
        # separate into mean and errors
        df_err = df[df['statistic'] == 'sigma']
        df = df[df['statistic'] == 'mean']


        # find unique times
        t_vals = np.unique(df['t'])
        plotting_arrays_y = []
        plotting_errors_y = []
        plotting_arrays_x = []
        for t in t_vals:
            # get values for this specific time
            psibars = list(df[df["t"] == t]['psibar'])
            psibar_errors = list(df_err[df_err["t"] == t]['psibar'])
            column_vals = list(df[df['t'] == t][column])
            error_vals = list(df_err[df_err['t'] == t][column])
            r_min_vals = list(df[df['t'] == t]['Rmin'])
            r_max_vals = list(df[df['t'] == t]['Rmax'])
            # get indices for sorting
            sorted_psi_indices = np.argsort(psibars)
            sorted_psi_indices_errors = np.argsort(psibar_errors)
            column_val_plotting = [column_vals[i] for i in sorted_psi_indices]
            errors_plotting = [error_vals[i] for i in sorted_psi_indices_errors]
            r_plotting = [(r_max_vals[i] - r_min_vals[i])/2 for i in sorted_psi_indices]
            # append values to plotting arrays
            plotting_arrays_x.append(r_plotting)
            plotting_arrays_y.append(column_val_plotting)
            plotting_errors_y.append(errors_plotting)

        # get colormap
        colormap = px.colors.sample_colorscale("Rainbow", [i / (len(t_vals) - 1) for i in range(len(t_vals))])
        if len(crash_df.t) > 1:
            colormap_crashes = px.colors.sample_colorscale("Jet", [i / (len(crash_df.t) - 1) for i in range(len(crash_df.t))])
        else:
            colormap_crashes = px.colors.sample_colorscale("Jet", [0])
        
        # Create a figure
        fig = go.Figure()
        
        # Add traces for each set of data
        plotted_crash_end_time_ind= -1
        for i in range(len(t_vals)):
            # if the last set of lines bracketed a crash, you don't need to fill this set in
            if i == plotted_crash_end_time_ind:
                continue
            
            # check if the current and next times bracket a crash
            if i < len(t_vals) - 1:
                is_crash, crash_ind, crash_start_time_ind, crash_end_time_ind = get_crash_index_bracket(crash_df, t_vals, i)
                if is_crash and crash_start_time_ind <= t_max and crash_end_time_ind >= t_min:
                    plotted_crash_end_time_ind = crash_end_time_ind
                    # add trace for before crash occurs
                    fig.add_trace(go.Scatter(
                        x=plotting_arrays_x[crash_start_time_ind], 
                        y=plotting_arrays_y[crash_start_time_ind],
                        error_y=dict(
                            type="data",  # Absolute error values
                            array=plotting_errors_y[crash_start_time_ind],  # Upper error
                            symmetric=True,  # Symmetric error bars
                        ),
                        mode='lines',
                        name=f"t={str(t_vals[crash_start_time_ind]*1000)[:4]}ms, BEFORE a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        line=dict(color=colormap_crashes[crash_ind], width=2, dash='dash'),
                        opacity=0.8,  # Similar to alpha in Matplotlib
                        hovertext=f"t={str(t_vals[crash_start_time_ind]*1000)[:4]}ms, BEFORE a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        hoverinfo='text'
                    ))
                    # add trace for after a crash occurs
                    fig.add_trace(go.Scatter(
                        x=plotting_arrays_x[crash_end_time_ind], 
                        y=plotting_arrays_y[crash_end_time_ind],
                        error_y=dict(
                            type="data",  # Absolute error values
                            array=plotting_errors_y[crash_end_time_ind],  # Upper error
                            symmetric=True,  # Symmetric error bars
                        ),
                        mode='lines',
                        name=f"t={str(t_vals[crash_end_time_ind]*1000)[:4]}ms, AFTER a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        line=dict(color=colormap_crashes[crash_ind], width=2, dash='solid'),
                        opacity=0.8,  # Similar to alpha in Matplotlib
                        hovertext=f"t={str(t_vals[crash_end_time_ind]*1000)[:4]}ms, AFTER a crash at {str(crash_df.t[crash_ind]*1000)[:4]}ms",
                        hoverinfo='text'
                    ))
                    continue
                    
                    
            fig.add_trace(go.Scatter(
                x=plotting_arrays_x[i], 
                y=plotting_arrays_y[i],
                mode='lines',
                name=f"t={str(t_vals[i])[:6]}",
                line=dict(color=colormap[i], width=2),
                opacity=0.2,  # Similar to alpha in Matplotlib
                hovertext=f"t={str(t_vals[i])[:6]}",  # Add custom hover text
                hoverinfo='text',
                showlegend=False
            ))
        
        
        t_vals_ms = np.zeros(len(t_vals))
        for i in range(len(t_vals)):
            t_vals_ms[i] = t_vals[i]*1000
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode='markers', hoverinfo="none", showlegend=False,
            marker=dict(
                colorscale=colormap, cmin=min(t_vals_ms), cmax=max(t_vals_ms), color=t_vals_ms, showscale=True,
                colorbar=dict(title="Time [ms]", x=1.4)
            )
        ))
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {column} over r<br>Shot {shot}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=22)
            ),
            xaxis_title=r"r",
            yaxis_title=column,  # Replace with actual column name if needed
            showlegend=True
        )
        
        if jupyter:
            fig.update_layout(
                width=900,  # Set figure width
                height=600,  # Set figure height
            )
            
        
        # Show the figure
        fig.show()
        
    else:
        print(f"column={column} is an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")


    return




def get_crash_index_bracket(crash_df, times, time_index):
    start_time, end_time, crash_start_time_ind, crash_end_time_ind = times[time_index], times[time_index + 1], time_index, time_index+1
    is_crash = False
    crash_ind = 0
    for i in range(len(crash_df.t)):
        if start_time < crash_df.pre_crash_t[i] and crash_df.pre_crash_t[i] < end_time:
            is_crash = True
            crash_ind = i
            while crash_df.post_crash_t[i] > end_time:
                if crash_end_time_ind == len(times)-1:
                    break
                crash_end_time_ind += 1
                end_time = times[crash_end_time_ind]
    
    return is_crash, crash_ind, crash_start_time_ind, crash_end_time_ind


# plot values over time at different psibar points
###################################################################################################
def plot_recon_singleshot_traces_of_different_psibars(shot, column, t_min=0, t_max=1000, error_bars=False, jupyter=False, sbc=Sbc()):
    # prepare and unpack crash data
    crash_df = load_crash_data([shot])
    
    sbc.experiment.set("pi3b")
    allowed_columns = list(sbc.column.list(asset='reconstruction_profile'))

    if column in allowed_columns:
        df = sbc.get(asset="reconstruction_profile", shot=shot, column=[column], criteria="statistic = mean OR statistic = sigma")
        # trim times
        df = df[df['t'] >= t_min]
        df = df[df['t'] <= t_max]
        # seperate into mean and errors
        df_err = df[df['statistic'] == 'sigma']
        df = df[df['statistic'] == 'mean']
        
        # find unique psibars
        psibar_vals = np.unique(df['psibar'])
        plotting_arrays_x = []
        plotting_arrays_y = []
        plotting_errors_y = []
        for pb_val in psibar_vals:
            # get values for this specific time
            times = list(df[df['psibar'] == pb_val]['t'])
            times_errors = list(df_err[df_err['psibar'] == pb_val]['t'])
            column_vals = list(df[df['psibar'] == pb_val][column])
            error_vals = list(df_err[df_err['psibar'] == pb_val][column])
            sorted_times = np.argsort(times)
            sorted_times_errors = np.argsort(times_errors)
            times_plotting = [times[i]*1000 for i in sorted_times]
            column_val_plotting = [column_vals[i] for i in sorted_times]
            errors_plotting = [error_vals[i] for i in sorted_times_errors]
            plotting_arrays_x.append(times_plotting)
            plotting_arrays_y.append(column_val_plotting)
            plotting_errors_y.append(errors_plotting)

        # get colormap
        colormap = px.colors.sample_colorscale("Rainbow", [i / (len(psibar_vals) - 1) for i in range(len(psibar_vals))])
        
        # Create a figure
        fig = go.Figure()
        
        # Add traces for each set of data
        if error_bars:
            for i in range(len(psibar_vals)):
                fig.add_trace(go.Scatter(
                    x=plotting_arrays_x[i], 
                    y=plotting_arrays_y[i],
                    error_y=dict(
                        type="data",  # Absolute error values
                        array=plotting_errors_y[i],  # Upper error
                        symmetric=True,  # Symmetric error bars
                    ),
                    mode='lines',
                    line=dict(color=colormap[i], width=2),
                    opacity=0.7,  # Similar to alpha in Matplotlib
                    hovertext=f"psibar={str(psibar_vals[i]).ljust(5, '0')}",  # Add custom hover text
                    hoverinfo='text',
                    showlegend=False  # Explicitly hide from legend

                ))
        else:
            for i in range(len(psibar_vals)):
                fig.add_trace(go.Scatter(
                    x=plotting_arrays_x[i], 
                    y=plotting_arrays_y[i],
                    mode='lines',
                    line=dict(color=colormap[i], width=2),
                    opacity=0.7,  # Similar to alpha in Matplotlib
                    hovertext=f"psibar={str(psibar_vals[i]).ljust(5, '0')}",  # Add custom hover text
                    hoverinfo='text',
                    showlegend=False  # Explicitly hide from legend
                ))
                
        for j in range(len(crash_df.t)):
            if list(crash_df.t)[j] <= t_max and list(crash_df.t)[j] >= t_min:
                # Add vertical lines
                fig.add_vline(x=list(crash_df.t)[j]*1000, line=dict(color='red', width=1, dash='solid'))
                fig.add_vline(x=list(crash_df.pre_crash_t)[j]*1000, line=dict(color='red', width=1, dash='dash'))
                fig.add_vline(x=list(crash_df.post_crash_t)[j]*1000, line=dict(color='red', width=1, dash='dash'))

                # Add shaded region between the vertical lines
                fig.add_vrect(
                    x0=list(crash_df.pre_crash_t)[j]*1000, x1=list(crash_df.post_crash_t)[j]*1000,
                    fillcolor='red',  # Red with 20% opacity
                    line_width=0,  # No border
                    name=f'Crash {list(crash_df.crash_number)[j]} at t={list(crash_df.t)[j]*1000}ms',
                    # hovertext=f'Crash {list(df_crash_singleshot.crash_number)[j]} at t={list(df_crash_singleshot.t)[j]}',
                    # hoverinfo='text',  # Enable text in hover
                    opacity=0.1,
                    showlegend=False  # Explicitly hide from legend
                )
                
        # add legend entry for crash
        fig.add_vrect(0, 0, fillcolor='red', legendgroup='group1', showlegend=True, opacity=0.4, line_width=0,
                        name=f'Crash Times')
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {column} over time at Different Values of Psibar<br>Shot {shot}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=22)
            ),
            xaxis_title=r"Time [ms]",
            yaxis_title=column,  # Replace with actual column name if needed
            legend_title="Legend"
        )
        
        if jupyter:
            fig.update_layout(
                width=900,  # Set figure width
                height=600,  # Set figure height
            )
        
        # Show the figure
        fig.show()
    
    else:
        print(f"column={column} is an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")
        
    return



###################################################################################################
###################################################################################################
###################################################################################################
# MULTISHOT PLOTTING FUNCTIONS
###################################################################################################
###################################################################################################
###################################################################################################


def plot_recon_multishot_traces_with_crashes(shots, column, t_min=0, t_max=1000, jupyter=False, plot_error=True, sbc=Sbc()):
    # prepare and unpack crash data
    crash_df = load_crash_data(shots)
    
    sbc.experiment.set("pi3b")
    allowed_columns = list(sbc.column.list(asset='reconstruction'))
    if column in allowed_columns:
        df = sbc.get(asset="reconstruction", shot=shots, column=[column], criteria="statistic = mean OR statistic = sigma")
        # trim times
        df = df[df['t'] >= t_min]
        df = df[df['t'] <= t_max]
        # seperate into mean and errors
        df_err = df[df['statistic'] == 'sigma']
        df = df[df['statistic'] == 'mean']
        
        # find unique shots
        if len(shots) > 1:
            shot_vals = np.unique(df['shot'])
        else:
            shot_vals = shots
        plotting_arrays_y = []
        plotting_errors_y = []
        plotting_arrays_x = []
        for s in shot_vals:
            # get values for this specific time
            if len(shot_vals) > 1:
                times = list(df[df['shot'] == s]['t'])
                times_errors = list(df_err[df_err['shot'] == s]['t'])
                column_vals = list(df[df['shot'] == s][column])
                error_vals = list(df_err[df_err['shot'] == s][column])
            else:
                times = list(df['t'])
                times_errors = list(df_err['t'])
                column_vals = list(df[column])
                error_vals = list(df_err[column])
            sorted_times = np.argsort(times)
            sorted_times_errors = np.argsort(times_errors)
            times_plotting = [times[i]*1000 for i in sorted_times]
            column_val_plotting = [column_vals[i] for i in sorted_times]
            errors_plotting = [error_vals[i] for i in sorted_times_errors]
            plotting_arrays_x.append(times_plotting)
            plotting_arrays_y.append(column_val_plotting)
            plotting_errors_y.append(errors_plotting)

        # get colormap
        if len(shot_vals) > 1:
            colormap = px.colors.sample_colorscale("Rainbow", [i / (len(shot_vals) - 1) for i in range(len(shot_vals))])
        else:
            colormap = px.colors.sample_colorscale("Rainbow", [0])
        
        # Create a figure
        fig = go.Figure()
        
        # Add traces for each set of data
        for i in range(len(shot_vals)):
            fig.add_trace(go.Scatter(
                x=plotting_arrays_x[i], 
                y=plotting_arrays_y[i],
                mode='lines',
                name=f"shot={int(shot_vals[i])}",
                line=dict(color=colormap[i], width=2),
                error_y=dict(
                    type="data",  # Absolute error values
                    array=plotting_errors_y[i],  # Upper error
                    symmetric=True,  # Symmetric error bars
                ) if plot_error==True else None,
                opacity=0.7,  # Similar to alpha in Matplotlib
                hovertext=f"shot={int(shot_vals[i])}",  # Add custom hover text
                hoverinfo='text'
            ))
            
            if len(shots) > 1:
                df_crash_singleshot = crash_df[crash_df.shot == shot_vals[i]]
            else:
                df_crash_singleshot = crash_df
            for j in range(len(df_crash_singleshot.t)):
                if list(df_crash_singleshot.t)[j] <= t_max and list(df_crash_singleshot.t)[j] >= t_min:
                    # Add vertical lines
                    fig.add_vline(x=list(df_crash_singleshot.t)[j]*1000, line=dict(color=colormap[i], width=1, dash='solid'))
                    fig.add_vline(x=list(df_crash_singleshot.pre_crash_t)[j]*1000, line=dict(color=colormap[i], width=1, dash='dash'))
                    fig.add_vline(x=list(df_crash_singleshot.post_crash_t)[j]*1000, line=dict(color=colormap[i], width=1, dash='dash'))

                    # Add shaded region between the vertical lines
                    fig.add_vrect(
                        x0=list(df_crash_singleshot.pre_crash_t)[j]*1000, x1=list(df_crash_singleshot.post_crash_t)[j]*1000,
                        fillcolor=colormap[i],  # Red with 20% opacity
                        line_width=0,  # No border
                        name=f'Crash {list(df_crash_singleshot.crash_number)[j]} at t={list(df_crash_singleshot.t)[j]*1000}ms',
                        # hovertext=f'Crash {list(df_crash_singleshot.crash_number)[j]} at t={list(df_crash_singleshot.t)[j]}',
                        # hoverinfo='text',  # Enable text in hover
                        opacity=0.1
                    )
                
            # add legend entry for crash
            fig.add_vrect(0, 0, fillcolor=colormap[i], legendgroup='group1', showlegend=True, opacity=0.4, line_width=0,
                          name=f'Shot {shot_vals[i]} Crash Region')
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {column} over Psibar<br>Shots {shot_vals}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=22)
            ),
            xaxis_title=r"Time [ms]",
            yaxis_title=column,  # Replace with actual column name if needed
            legend_title="Shots"
        )
        
        if jupyter:
            fig.update_layout(
                width=900,  # Set figure width
                height=600,  # Set figure height
            )
        
        # Show the figure
        fig.show() 
    
    else:
        print(f"column={column} is an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")
        
    return