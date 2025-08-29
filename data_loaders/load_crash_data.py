from gf_sandbox_client.sbc import Sbc



def load_crash_data(shot_list):
    sbc = Sbc()
    sbc.experiment.set("pi3b")
    sbc.project.set("axuv_crash")
    df = sbc.get(asset="axuv_crash", shot=shot_list)
    
    return df