from gf_sandbox_client.sbc import Sbc
import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
import plotly.express as px  # For colormaps


def plot_recon_singleshot_profile(shot, column, t_min, t_max):
    sbc = Sbc()
    sbc.experiment.set("pi3b")
    allowed_columns = ['Bpol', 'IntPsiVolume', 'Itor', 'Rmax', 'Rmin', 'Volume', 'XSectionArea', 'lam', 'n', 'pres', 'q']
    if column in :
        # load data and set min and max times
        df = sbc.get(asset="reconstruction_profile", shot=shot, column=["q"], criteria="statistic = mean OR statistic = sigma")
        df_err = df[df['statistic'] == 'sigma']
        df = df[df['statistic'] == 'mean']
        df = df[df['t'] >= t_min]
        df = df[df['t'] <= t_max]

        # find unique times
        t_vals = np.unique(df['t'])
        plotting_arrays_y = []
        plotting_errors_y = []
        plotting_arrays_x = []
        for t in t_vals:
            # get values for this specific time
            psibars = list(df[df["t"] == t]['psibar'])
            column_vals = list(df[df['t'] == t][column])
            error_vals = list(df_err[df_err['t'] == t][column]
            sorted_psi_indices = np.argsort(psibars)
            psibar_plotting = [psibars[i] for i in sorted_psi_indices]
            column_val_plotting = [column_vals[i] for i in sorted_psi_indices]
            plotting_arrays_x.append(psibar_plotting)
            plotting_arrays_y.append(column_val_plotting)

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
                name=f"t={str(t_vals[i])[:5]}",
                line=dict(color=colormap[i], width=2),
                error_y=dict(
                    type="data",  # Absolute error values
                    array=plotting_errors_y[i],  # Upper error
                    symmetric=True,  # Symmetric error bars
                ),
                opacity=0.7  # Similar to alpha in Matplotlib
            ))
        
        # Customize layout
        fig.update_layout(
            title=dict(
                text=f"Plot of {column} over psibar<br>Shot {shot}",  # Dynamic title
                x=0.5,  # Center title
                y=0.95,
                font=dict(size=22)
            ),
            width=900,  # Set figure width
            height=600,  # Set figure height
            xaxis_title=r"Psibar",
            yaxis_title=column,  # Replace with actual column name if needed
            legend_title="Time Steps"
        )
        
        # Show the figure
        fig.show() 
        
    else:
        print(f"column={column} is an invalid value.")
        print(f"\tPlease use one of the following values\n{allowed_columns}")


    return
