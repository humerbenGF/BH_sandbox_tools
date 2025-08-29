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


def plot_axuv(shot, sensor_number=21, t_min=0, t_max=1000, jupyter=False, sbc=Sbc(), error=False, experiment='pi3b'):
    sbc.experiment.set(experiment)
    allowed_columns = list(sbc.column.list(asset='reconstruction'))
    allowed_special_columns = list(sbc.column.list(asset='reconstruction_profile'))
    
    # get axuv data
    axuv_df = Sbc().get(experiment=experiment, asset="axuv_amps", shot=shot, criteria=f"sensor_number = {sensor_number}")
    axuv_t = np.array(axuv_df.t)
    axuv_A = np.array(axuv_df.A)
    axuv_t_sorting_indices = np.argsort(axuv_t)
    axuv_t = np.array([axuv_t[i] for i in axuv_t_sorting_indices])
    axuv_A = np.array([axuv_A[i] for i in axuv_t_sorting_indices])
    
    # Create a figure
    fig = go.Figure()
        
    # plot axuv
    fig.add_trace(go.Scatter(x=axuv_t, y=axuv_A, mode='lines', line=dict(color='orange', width=2),
                            hovertext=f"AXUV sn{sensor_number}", hoverinfo='x+y+text', name=f"axuv", showlegend=True)
                  )
    
    fig.show()
    
    return


def plot_axuv_and_recon_singleshot_dualaxis(shot, columns, psibar_location=0, sensor_number=21, t_min=0, t_max=1000, jupyter=False, sbc=Sbc(), error=False, experiment='pi3b'):
    sbc.experiment.set(experiment)
    allowed_columns = list(sbc.column.list(asset='reconstruction'))
    allowed_special_columns = list(sbc.column.list(asset='reconstruction_profile'))
    
    # get axuv data
    axuv_df = Sbc().get(experiment=experiment, asset="axuv_amps", shot=shot, criteria=f"sensor_number = {sensor_number}")
    axuv_t = np.array(axuv_df.t)
    axuv_A = np.array(axuv_df.A)
    axuv_t_sorting_indices = np.argsort(axuv_t)
    axuv_t = np.array([axuv_t[i] for i in axuv_t_sorting_indices])
    axuv_A = np.array([axuv_A[i] for i in axuv_t_sorting_indices])
    
    # columns
    all_columns = []
    all_special_columns = []
    plotting_columns = []
    
    columns_check=True
    for c in columns:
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
            plotting_columns.append(f"{column}(psibar={psibar_location})")




        # get colormap
        colormap = px.colors.sample_colorscale("Bluered", [i / (len(plotting_columns) - 1) for i in range(len(plotting_columns))])
        
        # Create a figure
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        # plot axuv
        fig.add_trace(go.Scatter(x=axuv_t, y=axuv_A, mode='lines', line=dict(color='orange', width=2),
                            hovertext=f"AXUV sn{sensor_number}", hoverinfo='x+y+text', name=f"axuv", showlegend=True),
                    secondary_y=False)
        
        # plot all columns
        for i in range(len(plotting_columns)):
            rgb = colormap[i]
            rgba = rgb.replace("rgb", "rgba").replace(")", ", 0.15)")  # 20% opacity
            
            if error:
                # lower error bound
                fig.add_trace(go.Scatter(x=plotting_arrays_x[i], y=(np.array(plotting_arrays_y[i])-np.array(plotting_errors_y[i])), mode='lines', line=dict(color='rgba(0,0,0,0)', width=0),
                                            hoverinfo='skip', showlegend=False),
                                secondary_y=True)
                # upper error bound
                fig.add_trace(go.Scatter(x=plotting_arrays_x[i], y=(np.array(plotting_arrays_y[i])+np.array(plotting_errors_y[i])), mode='lines', line=dict(color=colormap[i], width=0),
                                            hoverinfo='skip', fill='tonexty', fillcolor=rgba, showlegend=True,
                                            name=f"{plotting_columns[i]} 1 sigma error band"),
                                secondary_y=True)
            # main line
            fig.add_trace(go.Scatter(x=plotting_arrays_x[i], y=plotting_arrays_y[i], mode='lines', line=dict(color=colormap[i], width=2),
                                        hovertext=f"{plotting_columns[i]}", hoverinfo='x+y+text', name=f"{plotting_columns[i]}", showlegend=True),
                                secondary_y=True)
        
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of AXUV Photodiode Current (left axis) and {columns} (right axis) over Time<br>Shot {shot}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=28)
            ),
            xaxis_title=r"Time [ms]",
            yaxis_title=f"I_photodiode [A]",  # Replace with actual column name if needed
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
                title=f"{columns}",  # Secondary y-axis title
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


def plot_axuv_thomson(shot, sensor_number=21, jupyter=False, error=False):
    thomson_R_positions = [600, 730, 900]
    # get axuv data
    axuv_df = Sbc().get(experiment='pi3b', asset="axuv_amps", shot=shot, criteria=f"sensor_number = {sensor_number}")
    axuv_t = np.array(axuv_df.t)
    axuv_A = np.array(axuv_df.A)
    axuv_t_sorting_indices = np.argsort(axuv_t)
    axuv_t = np.array([axuv_t[i] for i in axuv_t_sorting_indices])
    axuv_A = np.array([axuv_A[i] for i in axuv_t_sorting_indices])
    
    # get thomson data
    thomson_df = Sbc().get(experiment='pi3b', asset="thomson_temperature", shot=shot)
        
    thomson_data = {}
    for pos in thomson_R_positions:
        # load data
        T = thomson_df[thomson_df.R == pos].Te
        T_err = thomson_df[thomson_df.R == pos].Te_err
        t = thomson_df[thomson_df.R == pos].t
        t_ind_sort = np.argsort(t)
        T = [T.iloc[i] for i in t_ind_sort]
        T_err = [T_err.iloc[i] for i in t_ind_sort]
        t = [t.iloc[i] for i in t_ind_sort]
        # save data to dict
        thomson_data[pos] = {'Te': T, 'Te_err':T_err, 't':t}
        
        
    
    
    

    # get colormap
    colormap = ['red', 'blue', 'black']
    
    # Create a figure
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # plot axuv
    fig.add_trace(go.Scatter(x=axuv_t, y=axuv_A, mode='lines', line=dict(color='orange', width=2),
                        hovertext=f"AXUV sn{sensor_number}", hoverinfo='x+y+text', name=f"axuv", showlegend=True),
                secondary_y=False)
    
    # plot thomson
    ind = 0
    for i in thomson_R_positions:
        fig.add_trace(go.Scatter(x=thomson_data[i]['t'], y=thomson_data[i]['Te'], 
                                 error_y=dict(array=thomson_data[i]['Te_err']), 
                                    mode='markers', marker=dict(color=colormap[ind]),
                                    hovertext=f"Thomson Te R={i}", hoverinfo='x+y+text', name=f"Thomson Te R={i}", showlegend=True),
                                secondary_y=True)
        ind += 1
    
    # Customize layout
    fig.update_layout(
        title=dict(
            text=f"Plot of AXUV Photodiode Current (left axis) and Thomson Te (right axis) over Time<br>Shot {shot}",  # Dynamic title
            x=0.5,  # Center title
            y=0.95,
            font=dict(size=28)
        ),
        xaxis_title=r"Time [ms]",
        yaxis_title=f"I_photodiode [A]",  # Replace with actual column name if needed
        legend_title=""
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
            title=f"Thomson Te [eV]",  # Secondary y-axis title
            overlaying='y',  # Overlay the secondary y-axis on the primary y-axis
            side='right',     # Place the secondary y-axis on the right
            title_font=dict(size=20),
            tickfont=dict(size=16),
            range=[0, None]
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
    
        
    return