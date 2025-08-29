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
from AXUV_crash_categorization.detect_features import detect_rational_q_surfaces



###################################################################################################
###################################################################################################
###################################################################################################
# SINGLESHOT PLOTTING FUNCTIONS
###################################################################################################
###################################################################################################
###################################################################################################

def plot_recon_singleshot_rational_surfaces_over_time(shot, column, rational_surfaces_list=[1,3/2,2,5/2,3], jupyter=False, sbc=Sbc(), markers=True):
    # prepare and unpack crash data
    crash_df = load_crash_data(shot)
    
    sbc.experiment.set("pi3b")
    sbc.asset.set('reconstruction_profile')
    allowed_columns = list(sbc.column.list())
    if column in allowed_columns:
        if column == 'psibar':
            df = sbc.get(asset="reconstruction_profile", shot=shot, column=['q'], criteria="statistic = mean")
        else:
            df = sbc.get(asset="reconstruction_profile", shot=shot, column=[column], criteria="statistic = mean")
        # load data and set min and max times
        df_rat_q = detect_rational_q_surfaces.detect_rational_q_surfaces_singleshot(shot, rational_surfaces_list, sbc=sbc)
        df_core = df_rat_q[df_rat_q.gt_qmin == False]
        df_edge = df_rat_q[df_rat_q.gt_qmin == True]
        
        plotting_arrays_y_core = []
        plotting_arrays_y_edge = []
        plotting_arrays_t = []
        for surface in rational_surfaces_list:
            times = np.sort(np.unique(df.t))
            # y array for core
            plotting_arrays_y_core.append([])
            # y array for edge
            plotting_arrays_y_edge.append([])
            # t array for both core and edge
            plotting_arrays_t.append([])
            
            for t_ind in range(len(times)):
                # sort arrays
                psibar_indices = np.argsort(np.array(df[df.t == times[t_ind]].psibar))
                psibar = np.array([np.array(df[df.t == times[t_ind]].psibar)[i] for i in psibar_indices])
                y_unsorted = np.array(df[df.t == times[t_ind]][column])
                while len(psibar) > len(y_unsorted):
                    psibar = np.delete(psibar, 0)
                    for i in range(len(psibar_indices)):
                        psibar_indices[i] = psibar_indices[i] - 1

                y = np.array([y_unsorted[i] for i in psibar_indices])

                # core
                df_core_singletime = df_core[df_core.t == times[t_ind]]
                psibar_rational = np.array(df_core_singletime[df_core_singletime.surface == surface].psibar)[0]
                if psibar_rational == np.nan:
                    plotting_arrays_y_core[-1].append(np.nan)
                else:
                    plotting_arrays_y_core[-1].append(linear_interp_extrap(psibar, y, psibar_rational))
                # edge
                df_edge_singletime = df_edge[df_edge.t == times[t_ind]]
                psibar_rational = np.array(df_edge_singletime[df_edge_singletime.surface == surface].psibar)[0]
                if psibar_rational == np.nan:
                    plotting_arrays_y_edge[-1].append(np.nan)
                else:
                    plotting_arrays_y_edge[-1].append(linear_interp_extrap(psibar, y, psibar_rational))
                
                # time
                plotting_arrays_t[-1].append(times[t_ind]*1000)
                


        colormap = px.colors.sample_colorscale("Rainbow", [i / (len(rational_surfaces_list) - 1) for i in range(len(rational_surfaces_list))])
            
        fig = go.Figure()
        
        for j in range(len(crash_df.t)):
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
        
        for i in range(len(plotting_arrays_y_core)):
            # core
            fig.add_trace(go.Scatter(
                x=plotting_arrays_t[i],
                y=plotting_arrays_y_core[i],
                mode=('lines+markers' if markers else 'lines'),
                name=f'Value of {column} at the q={rational_surfaces_list[i]} Surface' if not markers else f'Value of {column} at the q={rational_surfaces_list[i]} Surface (core)',
                marker=dict(
                    color=colormap[i],        # Marker color
                    symbol='circle',    # Marker symbol (circle, square, diamond, etc.)
                    line=dict(width=1),
                    size=10
                ),
                line=dict(color=colormap[i], width=2)
            ))
            # edge
            fig.add_trace(go.Scatter(
                x=plotting_arrays_t[i],
                y=plotting_arrays_y_edge[i],
                mode=('lines+markers' if markers else 'lines'),
                name=f'Value of {column} at the q={rational_surfaces_list[i]} Surface (edge)',
                marker=dict(
                    color=colormap[i],        # Marker color
                    symbol='x',    # Marker symbol (circle, square, diamond, etc.)
                    line=dict(width=1),
                    size=10
                ),
                line=dict(color=colormap[i], width=2),
                showlegend=markers
            ))

            # Update layout for better visualization
            fig.update_layout(
                title=f'Plot of {column} Over Time at Rational q Surfaces<br>Shot {shot}',
                yaxis_title=f'{column}',
                xaxis_title='Time [ms]',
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


def plot_recon_singleshot_rational_surfaces_psibar_gradients_over_time(shot, column, rational_surfaces_list=[1,3/2,2,5/2,3], jupyter=False, sbc=Sbc()):
    # prepare and unpack crash data
    crash_df = load_crash_data(shot)
    
    sbc.experiment.set("pi3b")
    allowed_columns = list(sbc.column.list(asset='reconstruction_profile'))
    if column in allowed_columns:
        if column == 'psibar':
            df = sbc.get(asset="reconstruction_profile", shot=shot, column=['q'], criteria="statistic = mean")
        else:
            df = sbc.get(asset="reconstruction_profile", shot=shot, column=[column], criteria="statistic = mean")
        # load data and set min and max times
        df_rat_q = detect_rational_q_surfaces.detect_rational_q_surfaces_singleshot(shot, rational_surfaces_list, sbc=sbc)
        df_core = df_rat_q[df_rat_q.gt_qmin == False]
        df_edge = df_rat_q[df_rat_q.gt_qmin == True]
        
        plotting_arrays_y_core = []
        plotting_arrays_y_edge = []
        plotting_arrays_t = []
        for surface in rational_surfaces_list:
            times = np.sort(np.unique(df.t))
            # y array for core
            plotting_arrays_y_core.append([])
            # y array for edge
            plotting_arrays_y_edge.append([])
            # t array for both core and edge
            plotting_arrays_t.append([])
            
            for t_ind in range(len(times)):
                # sort arrays
                psibar_indices = np.argsort(np.array(df[df.t == times[t_ind]].psibar))
                psibar = np.array([np.array(df[df.t == times[t_ind]].psibar)[i] for i in psibar_indices])
                y_unsorted = np.array(df[df.t == times[t_ind]][column])
                while len(psibar) > len(y_unsorted):
                    psibar = np.delete(psibar, 0)
                    for i in range(len(psibar_indices)):
                        psibar_indices[i] = psibar_indices[i] - 1

                y = np.array([y_unsorted[i] for i in psibar_indices])
                
                derivative_y = np.zeros(len(y)-1)
                derivative_psi = np.zeros(len(derivative_y))
                for i in range(len(derivative_y)):
                    derivative_y[i] = (y[i+1] - y[i]) / (psibar[i+1] - psibar[i])
                    derivative_psi[i] = (psibar[i+1] + psibar[i]) / 2

                # core
                df_core_singletime = df_core[df_core.t == times[t_ind]]
                psibar_rational = np.array(df_core_singletime[df_core_singletime.surface == surface].psibar)[0]
                if psibar_rational == np.nan:
                    plotting_arrays_y_core[-1].append(np.nan)
                else:
                    plotting_arrays_y_core[-1].append(linear_interp_extrap(derivative_psi, derivative_y, psibar_rational))
                # edge
                df_edge_singletime = df_edge[df_edge.t == times[t_ind]]
                psibar_rational = np.array(df_edge_singletime[df_edge_singletime.surface == surface].psibar)[0]
                if psibar_rational == np.nan:
                    plotting_arrays_y_edge[-1].append(np.nan)
                else:
                    plotting_arrays_y_edge[-1].append(linear_interp_extrap(derivative_psi, derivative_y, psibar_rational))
                
                # time
                plotting_arrays_t[-1].append(times[t_ind]*1000)
                


        colormap = px.colors.sample_colorscale("Rainbow", [i / (len(rational_surfaces_list) - 1) for i in range(len(rational_surfaces_list))])
            
        fig = go.Figure()
        
        for j in range(len(crash_df.t)):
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
        
        for i in range(len(plotting_arrays_y_core)):
            # core
            fig.add_trace(go.Scatter(
                x=plotting_arrays_t[i],
                y=plotting_arrays_y_core[i],
                mode='lines+markers',
                name=f'Derivative of {column} wrt Psibar at the q={rational_surfaces_list[i]} Surface (core)',
                marker=dict(
                    color=colormap[i],        # Marker color
                    symbol='circle',    # Marker symbol (circle, square, diamond, etc.)
                    line=dict(width=1),
                    size=10
                ),
                line=dict(color=colormap[i], width=2)
            ))
            # edge
            fig.add_trace(go.Scatter(
                x=plotting_arrays_t[i],
                y=plotting_arrays_y_edge[i],
                mode='lines+markers',
                name=f'Derivative of {column} wrt Psibar at the q={rational_surfaces_list[i]} Surface (edge)',
                marker=dict(
                    color=colormap[i],        # Marker color
                    symbol='x',    # Marker symbol (circle, square, diamond, etc.)
                    line=dict(width=1),
                    size=10
                ),
                line=dict(color=colormap[i], width=2)
            ))

            # Update layout for better visualization
            fig.update_layout(
                title=f'Derivative of {column} wrt Psibar Over Time at Rational q Surfaces<br>Shot {shot}',
                yaxis_title=f'd{column}/dPsibar',
                xaxis_title='Time [ms]',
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



def plot_recon_singleshot_rational_surfaces_r_gradients_over_time(shot, column, rational_surfaces_list=[1,3/2,2,5/2,3], jupyter=False, sbc=Sbc()):
    # prepare and unpack crash data
    crash_df = load_crash_data(shot)
    
    sbc.experiment.set("pi3b")
    allowed_columns = list(sbc.column.list(asset='reconstruction_profile'))
    if column in allowed_columns:
        if column == 'psibar':
            df = sbc.get(asset="reconstruction_profile", shot=shot, column=['q', "Rmin", "Rmax"], criteria="statistic = mean")
        else:
            df = sbc.get(asset="reconstruction_profile", shot=shot, column=[column, "Rmin", "Rmax"], criteria="statistic = mean")
        # load data and set min and max times
        df_rat_q = detect_rational_q_surfaces.detect_rational_q_surfaces_singleshot(shot, rational_surfaces_list, sbc=sbc)
        df_core = df_rat_q[df_rat_q.gt_qmin == False]
        df_edge = df_rat_q[df_rat_q.gt_qmin == True]
        
        plotting_arrays_y_core = []
        plotting_arrays_y_edge = []
        plotting_arrays_t = []
        for surface in rational_surfaces_list:
            times = np.sort(np.unique(df.t))
            # y array for core
            plotting_arrays_y_core.append([])
            # y array for edge
            plotting_arrays_y_edge.append([])
            # t array for both core and edge
            plotting_arrays_t.append([])
            
            for t_ind in range(len(times)):
                # sort arrays
                psibar_indices = np.argsort(np.array(df[df.t == times[t_ind]].psibar))
                psibar = np.array([np.array(df[df.t == times[t_ind]].psibar)[i] for i in psibar_indices])
                y_unsorted = np.array(df[df.t == times[t_ind]][column])
                rmin_unsorted = np.array(df[df.t == times[t_ind]]["Rmin"])
                rmax_unsorted = np.array(df[df.t == times[t_ind]]["Rmax"])
                rmin = np.array([rmin_unsorted[i] for i in psibar_indices])
                rmax = np.array([rmax_unsorted[i] for i in psibar_indices])
                while len(psibar) > len(y_unsorted):
                    psibar = np.delete(psibar, 0)
                    rmin = np.delete(rmin, 0)
                    rmax = np.delete(rmax, 0)
                    for i in range(len(psibar_indices)):
                        psibar_indices[i] = psibar_indices[i] - 1

                y = np.array([y_unsorted[i] for i in psibar_indices])
                r = np.array([(rmax[i] - rmin[i])/2 for i in range(len(rmin))])
                
                derivative_y = np.zeros(len(y)-1)
                derivative_r = np.zeros(len(derivative_y))
                derivative_psibar = np.zeros(len(derivative_y))
                for i in range(len(derivative_y)):
                    derivative_y[i] = (y[i+1] - y[i]) / (r[i+1] - r[i])
                    derivative_r[i] = (r[i+1] + r[i]) / 2
                    derivative_psibar[i] = (psibar[i+1] + psibar[i]) / 2

                # core
                df_core_singletime = df_core[df_core.t == times[t_ind]]
                psibar_rational = np.array(df_core_singletime[df_core_singletime.surface == surface].psibar)[0]
                if psibar_rational == np.nan:
                    plotting_arrays_y_core[-1].append(np.nan)
                else:
                    plotting_arrays_y_core[-1].append(linear_interp_extrap(derivative_psibar, derivative_y, psibar_rational))
                # edge
                df_edge_singletime = df_edge[df_edge.t == times[t_ind]]
                psibar_rational = np.array(df_edge_singletime[df_edge_singletime.surface == surface].psibar)[0]
                if psibar_rational == np.nan:
                    plotting_arrays_y_edge[-1].append(np.nan)
                else:
                    plotting_arrays_y_edge[-1].append(linear_interp_extrap(derivative_psibar, derivative_y, psibar_rational))
                
                # time
                plotting_arrays_t[-1].append(times[t_ind]*1000)
                


        colormap = px.colors.sample_colorscale("Rainbow", [i / (len(rational_surfaces_list) - 1) for i in range(len(rational_surfaces_list))])
            
        fig = go.Figure()
        
        for j in range(len(crash_df.t)):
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
        
        for i in range(len(plotting_arrays_y_core)):
            # core
            fig.add_trace(go.Scatter(
                x=plotting_arrays_t[i],
                y=plotting_arrays_y_core[i],
                mode='lines+markers',
                name=f'Derivative of {column} wrt r at the q={rational_surfaces_list[i]} Surface (core)',
                marker=dict(
                    color=colormap[i],        # Marker color
                    symbol='circle',    # Marker symbol (circle, square, diamond, etc.)
                    line=dict(width=1),
                    size=10
                ),
                line=dict(color=colormap[i], width=2)
            ))
            # edge
            fig.add_trace(go.Scatter(
                x=plotting_arrays_t[i],
                y=plotting_arrays_y_edge[i],
                mode='lines+markers',
                name=f'Derivative of {column} wrt r at the q={rational_surfaces_list[i]} Surface (edge)',
                marker=dict(
                    color=colormap[i],        # Marker color
                    symbol='x',    # Marker symbol (circle, square, diamond, etc.)
                    line=dict(width=1),
                    size=10
                ),
                line=dict(color=colormap[i], width=2)
            ))

            # Update layout for better visualization
            fig.update_layout(
                title=f'Derivative of {column} wrt r Over Time at Rational q Surfaces<br>Shot {shot}',
                yaxis_title=f'd{column}/dr',
                xaxis_title='Time [ms]',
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




###################################################################################################
###################################################################################################
###################################################################################################
# HELPER FUNCTIONS
###################################################################################################
###################################################################################################
###################################################################################################

def linear_interp_extrap(x, y, x1):
    """
    Perform linear interpolation and extrapolation.
    
    Parameters:
    - x: Array of x-values.
    - y: Array of y-values.
    - x1: The x-value where interpolation/extrapolation is needed.
    
    Returns:
    - y1: Interpolated or extrapolated y-value at x1.
    """
    if x1 < x[0]:
        # Linear extrapolation for x1 < min(x)
        slope = (y[1] - y[0]) / (x[1] - x[0])
        y1 = y[0] + slope * (x1 - x[0])
    elif x1 > x[-1]:
        # Linear extrapolation for x1 > max(x)
        slope = (y[-1] - y[-2]) / (x[-1] - x[-2])
        y1 = y[-1] + slope * (x1 - x[-1])
    else:
        # Linear interpolation within range
        y1 = np.interp(x1, x, y)
    
    return y1




if __name__ == '__main__':
    sbc = Sbc()
    sbc.user.set("humerben")
    sbc.project.set("high_time_res_recon_crashes")
    sbc.experiment.set("pi3b")
    plot_recon_singleshot_rational_surfaces_over_time(21441, "Volume", sbc=sbc)