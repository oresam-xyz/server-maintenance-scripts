import os
import subprocess
import json
import random
import string
from datetime import datetime

# Script version
SCRIPT_VERSION = "v4.7.0"
# Log folder path
LOG_FOLDER = "/home/janitor/logs/music_service"
# Generate a random string for the log file name
LOG_RANDOM_STRING = ''.join(random.choices(string.ascii_lowercase, k=8))
LOG_FILE = os.path.join(LOG_FOLDER, f"script_log_{LOG_RANDOM_STRING}.txt")
main_playlist_folder='/home/janitor/data/library/music/'
MUSIC_LOCATION='/home/janitor/scripts/music/music.json'

# Ensure the log folder exists
os.makedirs(LOG_FOLDER, exist_ok=True)

# Function to log messages
def log_message(message):
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{current_time}] {message}"
    print(log_entry)
    with open(LOG_FILE, 'a') as log:
        log.write(log_entry + '\n')

# Function to log exceptions and errors
def log_error(error_message):
    log_message(f"ERROR: {error_message}")

# Function to download music based on the input URL and folder name
def download_music(folder_name, url):
    os.makedirs(folder_name, exist_ok=True)
    log_message(f"Downloading music for {folder_name} from {url}")
    try:
        subprocess.run(["pipx", "run", "spotdl", url], cwd=folder_name, check=True)
    except subprocess.CalledProcessError:
        log_error(f"Failed to download music for {folder_name} from {url}")

# Check if pipx and jq are installed
try:
    subprocess.run(["pipx", "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    subprocess.run(["jq", "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
except subprocess.CalledProcessError:
    log_message("pipx and jq are required. Please install them.")
    exit(1)

log_message(f"Script version: {SCRIPT_VERSION}")

# Example JSON file (music.json) with the specified format
# Modify this file to include your desired music folders, links, and playlists.

with open(MUSIC_LOCATION) as json_file:
    data = json.load(json_file)
    log_message("Content of music file:\n" + json.dumps(data, indent=2))

# Process the JSON data
for main_folder, folder_data in data.items():
    if isinstance(folder_data, dict):
        for subfolder, link in folder_data.items():
            subfolder_path = os.path.join(main_playlist_folder, subfolder)
            if isinstance(link, list):
                for single_link in link:
                    download_music(subfolder_path, single_link)
            else:
                download_music(subfolder_path, link)
    elif isinstance(folder_data, list):
        for link in folder_data:
            download_music(main_playlist_folder + main_folder, link)

log_message("Downloads and playlist files generation complete.")
