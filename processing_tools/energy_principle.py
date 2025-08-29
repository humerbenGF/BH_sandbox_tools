# import standard libraries
###################################################################################################
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# import sandbox client
###################################################################################################
from gf_sandbox_client.sbc import Sbc



def calculate_energy_principle_singleshot(shot, sbc=Sbc()):
    sbc.experiment.set('pi3b')
    df = sbc.get(asset="reconstruction_profile", shot=shot, column=['Javg', 'Bpol', 'pres', 'Rmin', 'Rmax', 'Volume'], criteria="statistic = mean OR statistic = sigma")
    
    times = np.sort(np.unique(df.t))
    
    dW_array = []
    dW_dt_array = []
    times_array = []
    
    for t_ind in range(len(times)-1):
        cur_time = times[t_ind]
        next_time = times[t_ind + 1]
        df_curtime = df[(df.t == cur_time) & (df.statistic == 'mean') & (df.psibar > 0)]
        df_nexttime = df[(df.t == next_time) & (df.statistic == 'mean') & (df.psibar > 0)]
        
        # unpack and sort values for current time
            # unpack values from df
        psibar = np.array(df_curtime.psibar)
        Rmin = np.array(df_curtime.Rmin)
        Rmax = np.array(df_curtime.Rmax)
        Javg = np.array(df_curtime.Javg)
        Bpol = np.array(df_curtime.Bpol)
        pres = np.array(df_curtime.pres)
        V = np.array(df_curtime.Volume)
            # sort values
        psibar_sorting_indices = np.argsort(psibar)
        psibar = np.array([psibar[i] for i in psibar_sorting_indices])
        r = np.array([(Rmax[i]-Rmin[i])/2 for i in psibar_sorting_indices])
        Javg = np.array([Javg[i] for i in psibar_sorting_indices])
        Bpol = np.array([Bpol[i] for i in psibar_sorting_indices])
        pres = np.array([pres[i] for i in psibar_sorting_indices])
        V = np.array([V[i] for i in psibar_sorting_indices])
        
        # unpack and sort values for next time
            # unpack values from df
        psibar_next = np.array(df_nexttime.psibar)
        Rmin_next = np.array(df_nexttime.Rmin)
        Rmax_next = np.array(df_nexttime.Rmax)
        Javg_next = np.array(df_nexttime.Javg)
        Bpol_next = np.array(df_nexttime.Bpol)
        pres_next = np.array(df_nexttime.pres)
        V_next = np.array(df_nexttime.Volume)
            # sort values
        psibar_sorting_indices = np.argsort(psibar_next)
        psibar_next = np.array([psibar_next[i] for i in psibar_sorting_indices])
        r_next = np.array([(Rmax_next[i]-Rmin_next[i])/2 for i in psibar_sorting_indices])
        Javg_next = np.array([Javg_next[i] for i in psibar_sorting_indices])
        Bpol_next = np.array([Bpol_next[i] for i in psibar_sorting_indices])
        pres_next = np.array([pres_next[i] for i in psibar_sorting_indices])
        V_next = np.array([V_next[i] for i in psibar_sorting_indices])
        
        # calculate the partial derivative of p wrt r
        dp_dr_next = np.gradient(pres_next, r_next)
        
        V = np.append(V, 0)
        V_next = np.append(V_next, 0)
        
        dW = 0
        dt = next_time - cur_time
        for i in range(len(psibar)):
            dW += -0.5*((r_next[i] - r[i]))*(-1*Javg_next[i]*Bpol[i] -1*Javg[i]*Bpol_next[i]-dp_dr_next[i])*((V_next[i]-V_next[i-1])+(V[i]-V[i-1]))/2
            
        dW_array.append(dW)
        dW_dt_array.append(dW/dt)
        times_array.append((cur_time+next_time)/2)
        
    data_dict = {'dW':dW_array, 'dW_dt':dW_dt_array, 't':times_array}
    df = pd.DataFrame(data_dict)
    
    return df



if __name__ == '__main__':
    sbc=Sbc()
    sbc.project.set("high_time_res_recon_crashes")
    df = calculate_energy_principle_singleshot(22605, sbc=sbc)
    plt.plot(df.t, df.dW_dt)
    plt.savefig("test.png")