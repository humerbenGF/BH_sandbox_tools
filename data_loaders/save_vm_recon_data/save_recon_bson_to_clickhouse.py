from gf_sandbox_client.sbc import Sbc

import yaml
import re
import bson
import os
import numpy as np
import pandas as pd



###################################################################################################
###################################################################################################
###################################################################################################
# PROFILE DATA
###################################################################################################
###################################################################################################
###################################################################################################

def convert_bson_to_df_profile_multishot(shots, yaml_filepath="/home/jupyter-humerben/bh_sandbox_tools/data_loaders/save_vm_recon_data/recon_data_settings.yml"):
    # Load the YAML file
    with open(yaml_filepath, "r") as f:
        settings = yaml.safe_load(f)
    
    # load things from settings dict
    user = settings["_user"]
    asset_name = settings["_asset_name_profile"]
    project_name = settings["_project_name"]
    experiment = settings["_experiment"]
    
    # iterate through shots getting all the relevant shots and 
    for shot in shots:
        profile_df = convert_bson_to_df_profiles_singleshot(shot, settings)
        if profile_df is None:
            continue
        
        for i in range(len(profile_df)):
            Sbc().set(profile_df.iloc[[i]], user=user, asset=asset_name, project=project_name, experiment=experiment, shot=shot)
    
    # print(Sbc().get(user=user, asset=asset_name, project=project_name, experiment=experiment, shot=shot))

    return


def convert_bson_to_df_profiles_singleshot(shot, settings):
    # Apply raw string parsing
    for key, value in settings.items():
        settings[key] = parse_raw_string(value)
    
    # use the settings to make the path to bson files on the sandbox
    bson_folder_path = f"{settings['_recon_folder']}/{settings['_experiment']}/{shot}/process/{shot}/reconstruction"

    # make template to match with filenames to see if they should be loaded
    _field_names_re = settings["_field_names_re_profile"]
    _statistic_names_re = settings["_statistic_names_re_profile"]
    _filename_pattern = re.compile(_field_names_re + r"(\d{3})_" + _statistic_names_re)

    # load in the files present in the folder and see if there are any files present
    files = os.listdir(bson_folder_path)
    if len(files) == 0:
        print(f"No files available for Shot: {shot}")
        return None    
    
    # iterate through the files saving relevant info
    profile_data = {}
    for f in files:
        # check that the filenames match
        filename_match = _filename_pattern.match(f)
        if not filename_match:
            continue
        
        # load in bson file
        bson_file_path = f"{bson_folder_path}/{f}"
        bson_data_dict = load_bson_file(bson_file_path)[0]

        # unpack bson file into data and t      
        quantity = bson_data_dict['data']
        time = np.linspace(bson_data_dict['dim_meta'][0]["offset"],
                           bson_data_dict['dim_meta'][0]["offset"]+(round_to_sigfigs(bson_data_dict['dim_meta'][0]["delta"], 10)*(bson_data_dict['dim_meta'][0]["length"]-1)),
                           bson_data_dict['dim_meta'][0]["length"])
        
        # load fields
        field = filename_match.group(1)
        psibar = int(filename_match.group(2)) / 100.0
        statistic = filename_match.group(3)
        key = (psibar, statistic)
        if key not in profile_data:
            profile_data[key] = pd.DataFrame(data=time, columns=['t'])
            profile_data[key]['statistic'] = statistic
            profile_data[key]['psibar'] = psibar
        else:
            # Make sure the time values match at this radius
            assert np.all(profile_data[key]['t'] == time)
        
        profile_data[key][field] = np.array(quantity)
    
    # Verify we have data to insert
    if len(profile_data) == 0:
        return None
    
    # Insert the profile plasma data table
    profile_df = pd.concat([pd.DataFrame(x) for x in profile_data.values()], ignore_index=True)

    # Remove numbers in excess of a 32-bit float
    profile_df.loc[profile_df.Itor > np.finfo(np.float32).max, "Itor"] = np.nan
    profile_df.loc[profile_df.Itor < -np.finfo(np.float32).max, "Itor"] = np.nan

    return profile_df



###################################################################################################
###################################################################################################
###################################################################################################
# NON PROFILE DATA
###################################################################################################
###################################################################################################
###################################################################################################


def convert_bson_to_df_recon_multishot(shots, yaml_filepath="/home/jupyter-humerben/bh_sandbox_tools/data_loaders/save_vm_recon_data/recon_data_settings.yml"):
    # Load the YAML file
    with open(yaml_filepath, "r") as f:
        settings = yaml.safe_load(f)
    
    # load things from settings dict
    user = settings["_user"]
    asset_name = settings["_asset_name_recon"]
    project_name = settings["_project_name"]
    experiment = settings["_experiment"]
    
    # iterate through shots getting all the relevant shots and 
    for shot in shots:
        recon_df = convert_bson_to_df_recon_singleshot(shot, settings)
        if recon_df is None:
            continue

        for i in range(len(recon_df)):
            Sbc().set(recon_df.iloc[[i]], user=user, asset=asset_name, project=project_name, experiment=experiment, shot=shot)
    
    print(Sbc().get(user=user, asset=asset_name, project=project_name, experiment=experiment, shot=shot))

    return


def convert_bson_to_df_recon_singleshot(shot, settings):
    # Apply raw string parsing
    for key, value in settings.items():
        settings[key] = parse_raw_string(value)
    
    # use the settings to make the path to bson files on the sandbox
    bson_folder_path = f"{settings['_recon_folder']}/{settings['_experiment']}/{shot}/process/{shot}/reconstruction"

    # make template to match with filenames to see if they should be loaded
    _field_names_re = settings["_field_names_re_recon"]
    _statistic_names_re = settings["_statistic_names_re_recon"]
    _filename_pattern = re.compile(_field_names_re + "_" + _statistic_names_re)

    # load in the files present in the folder and see if there are any files present
    files = os.listdir(bson_folder_path)
    if len(files) == 0:
        print(f"No files available for Shot: {shot}")
        return None    
    
    # iterate through the files saving relevant info
    recon_data = {}
    for f in files:
        # check that the filenames match
        filename_match = _filename_pattern.match(f)
        if not filename_match:
            continue
        
        # load in bson file
        bson_file_path = f"{bson_folder_path}/{f}"
        bson_data_dict = load_bson_file(bson_file_path)[0]

        # unpack bson file into data and t      
        quantity = bson_data_dict['data']
        time = np.linspace(bson_data_dict['dim_meta'][0]["offset"],
                           bson_data_dict['dim_meta'][0]["offset"]+(round_to_sigfigs(bson_data_dict['dim_meta'][0]["delta"], 10)*(bson_data_dict['dim_meta'][0]["length"]-1)),
                           bson_data_dict['dim_meta'][0]["length"])
        
        # load fields
        field = filename_match.group(1)
        statistic = filename_match.group(2)
        key = (statistic)
        if key not in recon_data:
            recon_data[key] = pd.DataFrame(data=time, columns=['t'])
            recon_data[key]['statistic'] = statistic
        else:
            # Make sure the time values match at this radius
            assert np.all(recon_data[key]['t'] == time)
    
        recon_data[key][field] = np.array(quantity)

    
    # Verify we have data to insert
    if len(recon_data) == 0:
        return None
    
    # Insert the recon plasma data table
    recon_df = pd.concat([pd.DataFrame(x) for x in recon_data.values()], ignore_index=True)

    # Remove numbers in excess of a 32-bit float
    recon_df.loc[recon_df.Jaxis > np.finfo(np.float32).max, "Jaxis"] = np.nan
    recon_df.loc[recon_df.Jaxis < -np.finfo(np.float32).max, "Jaxis"] = np.nan
    recon_df.loc[recon_df.poloidal_power_per_shaft_decay > np.finfo(np.float32).max, "poloidal_power_per_shaft_decay"] = np.nan
    recon_df.loc[recon_df.poloidal_power_per_shaft_decay < -np.finfo(np.float32).max, "poloidal_power_per_shaft_decay"] = np.nan

    return recon_df


###################################################################################################
###################################################################################################
###################################################################################################
# HELPER FUNCTIONS
###################################################################################################
###################################################################################################
###################################################################################################


# Function to handle raw string notation
def parse_raw_string(value):
    if isinstance(value, str) and value.startswith("r\"") and value.endswith("\""):
        # Extract string and treat it as a raw string
        return re.sub(r"\\(.)", r"\1", value[2:-1])  # Unescape backslashes for raw strings
    return value


# function to load bson data
def load_bson_file(bson_file_path):
    # Read the BSON file
    with open(bson_file_path, "rb") as f:
        data = bson.decode_all(f.read())
        
    return data


# round out to sf
def round_to_sigfigs(num, n):
    if num == 0:
        return 0.0
    return round(num, n - int(__import__('math').floor(__import__('math').log10(abs(num)))) - 1)




if __name__ == '__main__':
    convert_bson_to_df_profile_multishot([21441])
    convert_bson_to_df_recon_multishot([21441])