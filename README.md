# server-maintenance-scripts

## Backups

### backup.py

Description:
This script manages backups based on the configuration provided in backup_config.json. The backup.py script is intended to be run daily, executing backups according to the specified schedule—daily backups run every day. The script incorporates a dynamic timestamp check to ensure backups adhere to the defined schedule.

Configurable Variables:

    "name": The name of the backup, also serving as a key in the script. Once set, it should not be changed.

    "schedule": Determines how often the backup runs, with options including daily, weekly, or monthly.

    "source_directories": Specifies the directories within the parent folder to be included in the backup.

    "ignore_file_types": Lists file types to be ignored during the backup process (e.g., _.mp3, _.mp4).

    "retention_count": Specifies the number of previous backups to retain, automatically deleting older backups beyond this count.

### clone_repos.py

This Python script automates the process of cloning or updating multiple GitLab repositories into a specified target folder. It also includes an optional feature to post updates to a Discord webhook.

Description:
The script takes a list of GitLab repository links and a target folder as input. For each repository, it checks if the target directory exists. If the directory exists, it updates the repository using git pull. If the directory does not exist, it clones the repository into the target folder. After each operation, it introduces a short sleep to avoid potential issues with rapid cloning or updating. Optionally, it can post a summary message to a Discord webhook, indicating which repositories were updated or cloned.

Configurable Variables:

    repo_links: A list of GitLab repository links with Personal Access Token (PAT). Update this list with the URLs of the repositories you want to manage.

    target_folder: The path to the target folder where repositories will be cloned or updated. The user is prompted to input this path.

    webhook_url: (Optional) Discord webhook URL for posting updates. If you don't want to use this feature, leave it empty.

Note: Make sure to have the requests library installed (pip install requests) for Discord webhook functionality. Ensure that the script has the necessary permissions to clone/update repositories and interact with Discord. Exercise caution, especially in production environments, as the script performs Git operations that may affect repository states.

## System

### docker_restart.py

This script is designed to restart Docker containers based on specific conditions and log the details of the restarts. Here's a short description and a list of configurable variables:

Description:
The script iterates through all Docker containers, checking their status and creation time. It restarts containers that have been running for at least two days or are listed in the container_name_ignore_list. Additionally, it logs information about the restarted containers, including the container ID, status, and running duration, and performs cleanup by removing old log files.

Configurable Variables:

    log_directory: The directory where log files are stored. You can change this to your preferred path.

    container_name_ignore_list: A list of container names that should always be ignored and not restarted.

Note: Ensure that the script has the necessary permissions to interact with Docker, and the Docker daemon is running. Additionally, be cautious when modifying the script, especially if dealing with production containers, as restarting containers may affect application availability.

### error_alert.py

Description:
This Python script is designed to scan log files within a specified directory and its subdirectories for errors. It identifies files containing errors or stack traces, logs the details, and generates an error report if any issues are found. The script uses a JSON file to keep track of previously scanned files, ensuring that it only considers new files in each run. If errors are detected, it generates a timestamped error report and sends a notification to a Discord webhook, alerting the specified user.

Configurable Variables:

- **DISCORD_WEBHOOK_URL**: Replace this variable with the actual Discord webhook URL where you want to receive notifications.

- **USER_ID_TO_MENTION**: Replace this variable with the user ID that you want to mention in the Discord notification.

- **SCANNED_FILES_PATH**: Configurable path for the JSON file to keep track of scanned files. Change this variable based on your preferred location.

Usage:

1. Ensure that the script has the necessary permissions to read log files, create reports, and send messages to Discord.

2. Customize the following variables based on your requirements:

   - `DISCORD_WEBHOOK_URL`: Discord webhook URL for notifications.
   - `USER_ID_TO_MENTION`: User ID to mention in Discord notifications.
   - `SCANNED_FILES_PATH`: Path for the JSON file tracking scanned files.

3. Run the script periodically to scan log files, detect errors, and notify about issues.

Note: The script logs information about scanned files and errors, helping to maintain an audit trail of log file scans and error detections.

## Music

### update_music.py

Description:
This script streamlines the process of managing music files by automatically generating playlists for each subfolder within a specified main music directory. It utilizes the os and subprocess modules to traverse through subdirectories, identify all ".mp3" files, and create corresponding playlists (.m3u). The script also ensures consistent ownership and group settings for both the playlists and the main music folder, allowing for efficient organization and management of music files.

Configurable Variables:

    owner: Defines the desired owner for the playlists and main music folder. Adjust this variable according to the preferred ownership.

    group: Specifies the desired group for the playlists and main music folder. Modify this variable to match the desired group.

    main_folder: Indicates the main music folder path. Update this variable to point to the desired root directory for music files.

Note: Ensure that the script is executed with sufficient permissions to modify file ownership and groups. Additionally, confirm that the specified main music folder contains subfolders with music files in the ".mp3" format. Exercise caution when adjusting ownership and group settings, especially if applied to sensitive directories.

### update_music.py

Description:
This script automates the creation of playlists for each subfolder within a specified main music folder. It operates by traversing through subdirectories, identifying music files with the ".mp3" extension, and generating a playlist (.m3u) for each subfolder. Additionally, the script ensures that the ownership and group of both the playlists and the main music folder are set as defined by the owner and group variables.

Configurable Variables:

    owner: Specifies the desired owner for the playlists and main music folder.

    group: Specifies the desired group for the playlists and main music folder.

    main_folder: Defines the main music folder path. Modify this to point to the desired root directory for music files.

Note: Ensure that the script is executed with appropriate permissions to modify file ownership and group, and that the specified main music folder contains subfolders with music files in the ".mp3" format. Additionally, exercise caution when adjusting ownership and group settings, especially if the script is applied to sensitive directories.

## Network

### switch_vpn_location.py

Description:
This script facilitates the management of a Mullvad VPN service by logging information, generating log files, and providing functions for switching to random locations. The script interacts with the Mullvad VPN service through commands, capturing and logging relevant information. It creates log entries with timestamps, manages log file cleanup, retrieves a list of available locations with IP addresses, and randomly switches to one of these locations.

Configurable Variables:

    relay_list_command: Defines the command for retrieving the Mullvad relay list. Modify only if the command structure changes.

    log_directory: Specifies the directory path where log files are stored. Adjust as needed.

    log_file_path: Defines the path for the log file, including a timestamp. Customize the log file naming convention or directory path if necessary.

    max_days_to_keep: Sets the threshold for the maximum number of days to retain log files. Adjust this variable based on the desired log retention period.

Note: Ensure that the script has appropriate permissions to run Mullvad commands and create/modify log files. The script is designed to enhance the Mullvad VPN service management by providing detailed logs and enabling random location switching for increased privacy.

### ufw_service.py

Description:
This script manages and logs changes to the UFW (Uncomplicated Firewall) configuration, allowing for the addition of manually specified and Docker container ports. It retrieves the list of currently allowed ports, saves them for reference, and then resets the firewall. After defining manual entries and Docker container ports, the script allows these ports and reloads the UFW to apply changes. A detailed log file is created in the specified directory, documenting the process and providing transparency into firewall modifications.

Configurable Variables:

    log_directory: Specifies the directory path for storing log files. Customize this variable based on your preferred location.

    manual_entries: Defines a list of manual entries for ports that should be allowed. Modify or extend this list to include additional ports.

Note: Ensure that the script is executed with sufficient permissions to modify the UFW configuration. The script is designed to enhance UFW management by allowing dynamic updates to the allowed ports, combining both manual and Docker container ports. The log file provides an audit trail of changes made to the firewall configuration.
