# import standard libraries
###################################################################################################
import numpy as np

# import sandbox client
###################################################################################################
from gf_sandbox_client.sbc import Sbc

def filter_by_lifetime(shots, min_lifetime, max_lifetime, sbc=Sbc(), exp='pi3b'):
    sbc.experiment.set(exp)
    df_multishot = sbc.get(asset="reconstruction", shot=shots, column=['Ipl'], criteria=f"statistic = mean AND t <= {max_lifetime} AND t >= {min_lifetime}")
    
    shots = list(np.sort(np.unique(df_multishot.shot)))
    
    return shots