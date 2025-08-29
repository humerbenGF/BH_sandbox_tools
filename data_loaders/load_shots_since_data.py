# import standard libraries
###################################################################################################
import numpy as np
import pandas as pd
import json

# import personal files
###################################################################################################
from data_loaders.load_json import load_json_file as load_json

def load_shots_since_into_df():
    json_dict = load_json("/home/jupyter-humerben/raw_data/shots_since.json")
    
    shots = []
    ss_li_pot = []
    ss_li_gun = []
    ss_air = []
    
    for k in json_dict.keys():
        shots.append(int(k))
        ss_li_gun.append(json_dict[k]['ss_li_gun'])
        ss_li_pot.append(json_dict[k]['ss_li_pot'])
        ss_air.append(json_dict[k]['ss_air'])
        
    df_dict = {'shot':shots, 'ss_li_gun':ss_li_gun, 'ss_li_pot':ss_li_pot, 'ss_air':ss_air}
    
    df = pd.DataFrame(df_dict)
    
    return df