import numpy as np

def get_phase_from_time_singlepoint_crash(crash_df, time_of_interest, lifetime=0.05):
    crash_times = np.array(crash_df.t)
    t_sorting_indices = np.argsort(crash_times)
    crash_times = np.append([0], [crash_times[i] for i in t_sorting_indices])
    crash_times = np.append([crash_times], [lifetime])
    
    for crash_index in range(len(crash_times)-1):
        if crash_times[crash_index] <= time_of_interest and crash_times[crash_index+1] >= time_of_interest:
            phase = crash_index + (time_of_interest - crash_times[crash_index])/(crash_times[crash_index+1]-crash_times[crash_index])
    
    return phase