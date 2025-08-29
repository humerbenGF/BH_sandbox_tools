import paramiko
import os

def retrieve_recon_files_from_vm_multishot(ssh_config_alias, local_folder_path, vm_folder_path, experiment, shots):
    print(f"RETRIEVING DATA FROM VM: {ssh_config_alias} // FOR {len(shots)} SHOTS IN THE RANGE [{min(shots)}-{max(shots)}]\n")
    for shot in shots:
        retrieve_recon_files_from_vm_singleshot(ssh_config_alias, local_folder_path, vm_folder_path, experiment, shot)
    
    return

def retrieve_recon_files_from_vm_singleshot(ssh_config_alias, local_folder_path, vm_folder_path, experiment, shot):
    print(f"RETRIEVING DATA FROM VM: {ssh_config_alias} // FOR SHOT {shot}")
    print("\tpreparing ssh functionality")
    # Load SSH config
    ssh_config = paramiko.SSHConfig()
    ssh_config_file = os.path.expanduser("~/.ssh/config")  # Make sure to use the full path to .ssh/config
    with open(ssh_config_file) as f:
        ssh_config.parse(f)

    # Get the configuration for the alias
    config = ssh_config.lookup(ssh_config_alias)

    # Extract necessary information from the config
    hostname = config.get('hostname')
    username = config.get('user')
    port = int(config.get('port', 22))  # Default to 22 if no port is specified
    identity_file = os.path.expanduser(config.get('identityfile', [None])[0])  # Expand ~ and use the first identity file if available

    # Create SSH client
    client = paramiko.SSHClient()
    # Automatically add unknown host keys
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    

    try:
        # Connect using the parsed configuration
        if identity_file:
            private_key = paramiko.RSAKey.from_private_key_file(identity_file)
            client.connect(hostname=hostname, username=username, port=port, pkey=private_key)
        else:
            client.connect(hostname=hostname, username=username, port=port)

        # Open SFTP session
        sftp = client.open_sftp()
        
        print("\tssh has been connected")

        # Create local folder if it doesn't exist
        def mkdir_p(local_directory):
            if not os.path.exists(local_directory):
                os.makedirs(local_directory)

        # Download folder recursively
        def download_folder(remote_folder, local_folder):
            mkdir_p(local_folder)

            # List files and directories in the remote folder
            for item in sftp.listdir_attr(remote_folder):
                remote_path = os.path.join(remote_folder, item.filename).replace("\\", "/")
                local_path = os.path.join(local_folder, item.filename)

                # Check if item is a directory
                if item.st_mode & 0o40000:  # Check for directory
                    download_folder(remote_path, local_path)
                else:
                    sftp.get(remote_path, local_path)

        # Set remote and local folder paths
        remote_folder_path = os.path.join(vm_folder_path, experiment, str(shot)).replace("\\", "/")
        local_folder_path = os.path.join(local_folder_path, experiment, str(shot))

        print(f"\tbeginning to download data from {ssh_config_alias}")
        # Start downloading the folder
        download_folder(remote_folder_path, local_folder_path)
        print(f"\tfinished downloading data from {ssh_config_alias}\n")


    finally:
        # Close the connection
        sftp.close()
        client.close()

        
if __name__ == '__main__':
    # folder paths
    local_folder_path, vm_folder_path = "/home/jupyter-humerben/local_recon/bson_data", "/home/benjamin.humer@gf.local/local_recon"
    
    # shot and experiment
    experiment, shots = "pi3b", [21441, 22287]
    
    # vm location (this is the alias used in your ~/.ssh/config)
    bh_vm = "bh_vm"
    
    # Retrieve the recon files
    retrieve_recon_files_from_vm_multishot(bh_vm, local_folder_path, vm_folder_path, experiment, shots)
