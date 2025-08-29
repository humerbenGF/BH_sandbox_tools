# import standard libraries
###################################################################################################
import numpy as np

# import sandbox client
###################################################################################################
from gf_sandbox_client.sbc import Sbc

def filter_by_sustain(shots, min_sustain, max_sustain, sbc=Sbc(), exp='pi3b'):
    sbc.experiment.set(exp)
    df_multishot = sbc.get(asset="shot_log", shot=shots, criteria=f"sustain <= {max_sustain} AND sustain >= {min_sustain}")
    
    
    shots = list(np.sort(np.unique(df_multishot.shot)))
    
    return shots