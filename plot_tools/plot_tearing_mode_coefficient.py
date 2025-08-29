# import libraries
#################################################################
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import bisect


# import personal files
#################################################################
import AXUV_crash_categorization.detect_features.calculate_tearing_mode_equation_coefficient as calc_tearing_mode


# import gf_sandbox
#################################################################
from gf_sandbox_client.sbc import Sbc




def plot_tearing_mode_coeff(shot, rational_surface=2, t_min=0, t_max=1000, sbc=Sbc(), polyfit_deg_J=6, polyfit_deg_r=6, polyfit_deg_q=6, polyfit_deg_Bpol=5, num_psibar_points=100):
    # load data and set min and max times
        # get the df of tearing modes
    df, df_fine, df_rat = calc_tearing_mode.calculate_tearing_mode_coefficient_singleshot(
        shot, [rational_surface], sbc, polyfit_deg_J, polyfit_deg_r, polyfit_deg_q, polyfit_deg_Bpol, num_psibar_points)
        # trim times
    df = df[df['t'] >= t_min]
    df = df[df['t'] <= t_max]

    # find unique times
    times = np.sort(np.unique(df['t']))
    plotting_arrays_x = []
    plotting_arrays_y = []
    plotting_arrays_x_fine = []
    plotting_arrays_y_fine = []
    for t_ind in range(len(times)):
        # coarse values
        df_st = df[df.t == times[t_ind]]
        df_st = df_st[df_st.surface == rational_surface]
        # get values for this specific time
        psibars = list(df_st['psibar'])
        constant_vals = list(df_st['constant'])
        sorted_psi_indices = np.argsort(psibars)
        psibar_plotting = [psibars[i] for i in sorted_psi_indices]
        constant_vals_plotting = [constant_vals[i] for i in sorted_psi_indices]
        
        # fine values
        df_st_fine = df_fine[df_fine.t == times[t_ind]]
        df_st_fine = df_st_fine[df_st_fine.surface == rational_surface]
        # get values for this specific time
        psibars_fine = list(df_st_fine['psibar'])
        constant_vals_fine = list(df_st_fine['constant'])
        sorted_psi_indices_fine = np.argsort(psibars_fine)
        psibar_plotting_fine = [psibars_fine[i] for i in sorted_psi_indices_fine]
        constant_vals_plotting_fine = [constant_vals_fine[i] for i in sorted_psi_indices_fine]
        
        # set arrays
        plotting_arrays_x.append(psibar_plotting)
        plotting_arrays_y.append(constant_vals_plotting)
        plotting_arrays_x_fine.append(psibar_plotting_fine)
        plotting_arrays_y_fine.append(constant_vals_plotting_fine)
    
    
    fig = go.Figure()
    colormap = px.colors.sample_colorscale("Rainbow", [i / (len(times) - 1) for i in range(len(times))])
    
    # add lines for the fine data
    for t_ind in range(len(times)):
        # split up line into sub segments
        # indices_list = [0,
        #  bisect.bisect_left(plotting_arrays_x_fine[t_ind], df_rat[(df_rat.surface == rational_surface) & (df_rat.t == times[t_ind]) & (df_rat.gt_qmin == False)]["psibar"].iloc[0]),
        #  bisect.bisect_left(plotting_arrays_x_fine[t_ind], df_rat[(df_rat.surface == rational_surface) & (df_rat.t == times[t_ind]) & (df_rat.gt_qmin == True)]["psibar"].iloc[0]),
        #  -1]
        
        # # print(indices_list)
        
        # for i in range(3):
        #     fig.add_trace(go.Scatter(
        #         x=plotting_arrays_x_fine[t_ind][(indices_list[i]+int(num_psibar_points/100)):(indices_list[i+1]-int(num_psibar_points/100))],
        #         y=plotting_arrays_y_fine[t_ind][(indices_list[i]+int(num_psibar_points/100)):(indices_list[i+1]-int(num_psibar_points/100))],
        #         mode='lines',
        #         name=f't={str(round(times[t_ind]*1000, 3))[:4]}ms',
        #         line=dict(color=colormap[t_ind]),
        #         hovertext=f"t={str(round(times[t_ind]*1000, 3))[:4]}ms",
        #         hoverinfo="x+y+text",
        #         showlegend=True
        #     ))
        
        fig.add_trace(go.Scatter(
            x=plotting_arrays_x_fine[t_ind],
            y=plotting_arrays_y_fine[t_ind],
            mode='lines',
            name=f't={str(round(times[t_ind]*1000, 3))[:4]}ms',
            line=dict(color=colormap[t_ind]),
            hovertext=f"t={str(round(times[t_ind]*1000, 3))[:4]}ms",
            hoverinfo="x+y+text",
            showlegend=True
        ))
        
    
    # add markers for the coarse data
    for t_ind in range(len(times)):
        fig.add_trace(go.Scatter(
            x=plotting_arrays_x[t_ind],
            y=plotting_arrays_y[t_ind],
            mode='markers',
            name=f't={str(round(times[t_ind]*1000, 3))[:4]}ms',
            marker=dict(color=colormap[t_ind]),
            showlegend=False
        ))
    
    
    # Update layout for better visualization
    fig.update_layout(
        title=f'Constant of tearing Mode Stability PDE over Psibar<br>Shot {shot}',
        xaxis_title=f'Psibar',
        yaxis_title='Constant',
        showlegend=True
    )
    
    fig.show()
    
    
    
    
    return







if __name__ == '__main__':
    sbc = Sbc()
    sbc.project.set("high_time_res_recon_crashes")
    plot_tearing_mode_coeff(22289, num_psibar_points=10000, sbc=sbc)