# import standard libraries
###################################################################################################
import numpy as np




def check_is_crash_before_time(crash_df_singleshot, time_of_interest):
    times = np.array(crash_df_singleshot.t)
    
    if len(times) == 0:
        return False
    if min(times) < time_of_interest:
        return True
    
    return False