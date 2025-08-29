# import standard libraries
###################################################################################################
import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# import sandbox client
###################################################################################################
from gf_sandbox_client.sbc import Sbc


# import personal files
###################################################################################################
import plot_tools.plotly_dash_app as plotly_dash_app


###################################################################################################
###################################################################################################
###################################################################################################
# SINGLESHOT PLOTTING FUNCTIONS
###################################################################################################
###################################################################################################
###################################################################################################


# plot profiles over psibar
###################################################################################################
def plot_recon_singleshot_profiles(shot, column, t_min=0, t_max=1000, jupyter=False, sbc=Sbc()):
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
        
        # Create a figure
        fig = go.Figure()
        
        # Add traces for each set of data
        for i in range(len(t_vals)):
            fig.add_trace(go.Scatter(
                x=plotting_arrays_x[i], 
                y=plotting_arrays_y[i],
                mode='lines',
                line=dict(color=colormap[i], width=2),
                error_y=dict(
                    type="data",  # Absolute error values
                    array=plotting_errors_y[i],  # Upper error
                    symmetric=True,  # Symmetric error bars
                ),
                opacity=0.7,  # Similar to alpha in Matplotlib
                hovertext=f"t={str(t_vals[i]*1000)[:5]}",  # Add custom hover text
                hoverinfo='text'
            ))
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {column} over Psibar<br>Shot {shot}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=22)
            ),
            xaxis_title=r"Psibar",
            yaxis_title=column,  # Replace with actual column name if needed
            legend_title="Time Labels"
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


# plot values over time at different psibar points
###################################################################################################
def plot_recon_singleshot_traces_of_different_psibars(shot, column, t_min=0, t_max=1000, error_bars=False, jupyter=False, sbc=Sbc()):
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
                    hovertext=f"psibar={str(psibar_vals[i]).ljust(4, '0')}",  # Add custom hover text
                    hoverinfo='text'
                ))
        else:
            for i in range(len(psibar_vals)):
                fig.add_trace(go.Scatter(
                    x=plotting_arrays_x[i], 
                    y=plotting_arrays_y[i],
                    mode='lines',
                    name=f"Psibar={str(psibar_vals[i]).ljust(4, '0')}",
                    line=dict(color=colormap[i], width=2),
                    opacity=0.7,  # Similar to alpha in Matplotlib
                    hovertext=f"psibar={str(psibar_vals[i]).ljust(4, '0')}",  # Add custom hover text
                    hoverinfo='text'
                ))
        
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
            legend_title="Psibar Value"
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

def plot_recon_singleshot_dualaxis(shot, columns_ax1, columns_ax2, psibar_location, t_min=0, t_max=1000, jupyter=False, sbc=Sbc(), error=False):
    sbc.experiment.set("pi3b")
    allowed_columns = list(sbc.column.list(asset='reconstruction'))
    allowed_special_columns = list(sbc.column.list(asset='reconstruction_profile'))
    
    # columns
    all_columns = []
    all_special_columns = []
    plotting_columns = []
    
    columns_check=True
    for column_list in [columns_ax1, columns_ax2]:
        for c in column_list:
            if c in allowed_columns:
                all_columns.append(c)
            elif c in allowed_special_columns:
                all_special_columns.append(c)
            else:
                columns_check = False
    
    
    if columns_check:
        # load the data for both plots
        df = sbc.get(asset="reconstruction", shot=shot, column=all_columns, criteria="statistic = mean OR statistic = sigma")
        df_special = sbc.get(asset="reconstruction_profile", shot=shot, column=all_special_columns, criteria="statistic = mean OR statistic = sigma")
        # trim times
            # all
        df = df[df['t'] >= t_min]
        df = df[df['t'] <= t_max]
            # special
        df_special = df_special[df_special['t'] >= t_min]
        df_special = df_special[df_special['t'] <= t_max]
        # seperate into mean and errors
            # all
        df_err = df[df['statistic'] == 'sigma']
        df = df[df['statistic'] == 'mean']
            # special
        df_special_err = df_special[df_special['statistic'] == 'sigma']
        df_special = df_special[df_special['statistic'] == 'mean']
        
        # initialize arrays of plotting values
        plotting_arrays_y = []
        plotting_errors_y = []
        plotting_arrays_x = []
        
        
        # sort times and error times
            # sort times
        times = np.array(df.t)
        time_sorting_indices = np.argsort(np.array(times))
        sorted_times = np.array([times[i] for i in time_sorting_indices])
            # sort error times
        times_err = df_err.t
        time_sorting_indices_err = np.argsort(np.array(times_err))
        
        # get standard columns
        for column in all_columns:
            # get values for this specific time
                # get the column and its errors
            column_vals = list(df[column])
            error_vals = list(df_err[column])
                # sort the values
            sorted_column_vals = [column_vals[i] for i in time_sorting_indices]
            sorted_error_vals = [error_vals[i] for i in time_sorting_indices_err]
                # set the plotting values
            plotting_arrays_x.append(sorted_times)
            plotting_arrays_y.append(sorted_column_vals)
            plotting_errors_y.append(sorted_error_vals)
            plotting_columns.append(column)
        
        
        # sort times and error times
            # sort times
        times = np.array(df_special[df_special.psibar == psibar_location].t)
        time_sorting_indices = np.argsort(np.array(times))
        sorted_times = np.array([times[i] for i in time_sorting_indices])
            # sort error times
        times_err = np.array(df_special_err[df_special_err.psibar == psibar_location].t)
        time_sorting_indices_err = np.argsort(np.array(times_err))
        
        
        # get special columns
        for column in all_special_columns:
            # get values for this specific time
                # get the column and its errors
            column_vals = list(df_special[df_special.psibar == psibar_location][column])
            error_vals = list(df_special_err[df_special_err.psibar == psibar_location][column])
                # sort the values
            sorted_column_vals = [column_vals[i] for i in time_sorting_indices]
            sorted_error_vals = [error_vals[i] for i in time_sorting_indices_err]
                # set the plotting values
            plotting_arrays_x.append(sorted_times)
            plotting_arrays_y.append(sorted_column_vals)
            plotting_errors_y.append(sorted_error_vals)
            plotting_columns.append(column)




        # get colormap
        colormap = px.colors.sample_colorscale("Bluered", [i / (len(plotting_columns) - 1) for i in range(len(plotting_columns))])
        
        # Create a figure
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        
        
        # plot all columns
        for i in range(len(plotting_columns)):
            rgb = colormap[i]
            rgba = rgb.replace("rgb", "rgba").replace(")", ", 0.15)")  # 20% opacity
            
            if error:
                # lower error bound
                fig.add_trace(go.Scatter(x=plotting_arrays_x[i], y=(np.array(plotting_arrays_y[i])-np.array(plotting_errors_y[i])), mode='lines', line=dict(color='rgba(0,0,0,0)', width=0),
                                            hoverinfo='skip', showlegend=False),
                                secondary_y=(plotting_columns[i] in columns_ax2))
                # upper error bound
                fig.add_trace(go.Scatter(x=plotting_arrays_x[i], y=(np.array(plotting_arrays_y[i])+np.array(plotting_errors_y[i])), mode='lines', line=dict(color=colormap[i], width=0),
                                            hoverinfo='skip', fill='tonexty', fillcolor=rgba, showlegend=True,
                                            name=f"{plotting_columns[i]} 1 sigma error band"),
                                secondary_y=(plotting_columns[i] in columns_ax2))
            # main line
            fig.add_trace(go.Scatter(x=plotting_arrays_x[i], y=plotting_arrays_y[i], mode='lines', line=dict(color=colormap[i], width=2),
                                        hovertext=f"{plotting_columns[i]}", hoverinfo='x+y+text', name=f"{plotting_columns[i]}", showlegend=True),
                                secondary_y=(plotting_columns[i] in columns_ax2))    
        
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {columns_ax1} (left axis) and {columns_ax2} (right axis) over Time<br>Shot {shot}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=28)
            ),
            xaxis_title=r"Time [ms]",
            yaxis_title=f"{columns_ax1}",  # Replace with actual column name if needed
            legend_title="Columns"
        )
        
        fig.update_layout(
            xaxis=dict(
                title_font=dict(size=20),
                tickfont=dict(size=16)
            ),
            yaxis=dict(
                title_font=dict(size=20),
                tickfont=dict(size=16)
            ),
            yaxis2=dict(
                title=f"{columns_ax2}",  # Secondary y-axis title
                overlaying='y',  # Overlay the secondary y-axis on the primary y-axis
                side='right',     # Place the secondary y-axis on the right
                title_font=dict(size=20),
                tickfont=dict(size=16)
            ),
            legend=dict(
                font=dict(size=20)
            )
        )
        
        if jupyter:
            fig.update_layout(
                width=900,  # Set figure width
                height=600,  # Set figure height
            )
        
        # Show the figure
        fig.show() 
    
    else:
        print(f"column={all_columns} has an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")
        
    return





###################################################################################################
###################################################################################################
###################################################################################################
# MULTISHOT PLOTTING FUNCTIONS
###################################################################################################
###################################################################################################
###################################################################################################


def plot_recon_multishot_traces(shots, column, t_min=0, t_max=1000, jupyter=False, sbc=Sbc()):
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
        shot_vals = np.unique(df['shot'])
        plotting_arrays_y = []
        plotting_errors_y = []
        plotting_arrays_x = []
        for s in shot_vals:
            # get values for this specific time
            times = list(df[df['shot'] == s]['t'])
            times_errors = list(df_err[df_err['shot'] == s]['t'])
            column_vals = list(df[df['shot'] == s][column])
            error_vals = list(df_err[df_err['shot'] == s][column])
            sorted_times = np.argsort(times)
            sorted_times_errors = np.argsort(times_errors)
            times_plotting = [times[i]*1000 for i in sorted_times]
            column_val_plotting = [column_vals[i] for i in sorted_times]
            errors_plotting = [error_vals[i] for i in sorted_times_errors]
            plotting_arrays_x.append(times_plotting)
            plotting_arrays_y.append(column_val_plotting)
            plotting_errors_y.append(errors_plotting)

        # get colormap
        colormap = px.colors.sample_colorscale("Rainbow", [i / (len(shot_vals) - 1) for i in range(len(shot_vals))])
        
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
                ),
                opacity=0.7,  # Similar to alpha in Matplotlib
                hovertext=f"shot={int(shot_vals[i])}",  # Add custom hover text
                hoverinfo='text'
            ))
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {column} over psibar<br>Shots {shot_vals}",  # Dynamic title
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


