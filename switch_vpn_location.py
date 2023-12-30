import subprocess
import random
import string
from datetime import datetime
import os

# Define the Mullvad relay list command
relay_list_command = "mullvad relay list"

# Define the directory path for log files
log_directory = "/home/janitor/logs/vpn_service"

# Define the log file path
log_file_path = f"{log_directory}/vpn_service_{datetime.now().strftime('%Y%m%d%H%M%S')}.txt"

# Function to log messages
def log_message(message):
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{current_time}] {message}"
    print(log_entry)
    with open(log_file_path, 'a') as log_file:
        log_file.write(log_entry + '\n')

# Function to clean up old log files
def cleanup_old_logs():
    current_date = datetime.now().date()
    log_files = os.listdir(log_directory)

    for log_file in log_files:
        file_path = os.path.join(log_directory, log_file)

        # Check if the file is a log file (ends with .txt)
        if log_file.endswith('.txt'):
            try:
                # Extract the date part from the log file name
                log_date = datetime.strptime(log_file.split('_')[1].split('.')[0], '%Y%m%d').date()

                # Calculate the difference in days
                days_difference = (current_date - log_date).days

                # Set a threshold for how many days of log files to keep
                max_days_to_keep = 1  # Change this to the desired number of days

                if days_difference > max_days_to_keep:
                    os.remove(file_path)
                    log_message(f"Removed log file: {file_path}") 
            except ValueError:
                # If the file name format is not as expected, skip it
                pass

# Function to get a list of locations with IP addresses
def get_locations_with_ip_addresses():
    locations = []
    try:
        # Run the relay list command and capture the output
        output = subprocess.check_output(relay_list_command, shell=True, text=True)
        # log_message("Location list retrieved")  # Log the location list retrieval
        # log_message("Location List:")  # Log the entire location list

        # Split the output into lines
        lines = output.splitlines()

        # for line in lines:
        #     log_message(line)

        # Iterate through the lines to extract locations with IP addresses
        for line in lines:
            if line.strip() != "":
                if not line.startswith("    "):
                    # This line contains the location name, extract the first name
                    location_name = line.strip().split(' ')[0]

                    # Check if the location_name starts with a capital letter
                    if not location_name[0].isupper():
                        locations.append(location_name)

        # Log the extracted locations
        # log_message("Extracted Locations:")
        # for loc in locations:
        #     log_message(loc)

        return locations
    except subprocess.CalledProcessError as e:
        log_message(f"Error while getting location list: {e}")
        return []

# Function to switch to a random location
def switch_to_random_location(locations):
    if not locations:
        log_message("No suitable locations found")
        return

    # Randomly select a location name
    selected_location = random.choice(locations)

    # Generate the relay set command
    relay_set_command = f"mullvad relay set location {selected_location}"

    # Run the relay set command to switch to the selected location
    subprocess.run(relay_set_command, shell=True)

    # Log the location change with a timestamp using the log_message function
    log_message(f"Switched to location: {selected_location}")

if __name__ == "__main__":
    log_message(f"Log file generated: {log_file_path}")

    # Get the list of suitable location names
    locations = get_locations_with_ip_addresses()

    # Switch to a random location and log the change using the log_message function
    switch_to_random_location(locations)

    # Clean up old log files
    cleanup_old_logs()
