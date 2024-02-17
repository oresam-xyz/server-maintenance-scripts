import os
import time
import requests
import json
import logging

# Discord Webhook URL
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1206500858678878239/BH_rLR5PJuScfQmzK0uYZZ2ZsUnVfQiaeL-m4V-hTjVG4ld_0BnJtExnfU9HcdB6Jt4r"
USER_ID_TO_MENTION = "1117853417554067509"  # Replace with the actual user ID

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configurable path for scanned files
SCANNED_FILES_PATH = "/home/janitor/scripts/system/scanned_log_files.json"

def load_scanned_files():
    if os.path.exists(SCANNED_FILES_PATH):
        with open(SCANNED_FILES_PATH, "r") as f:
            return json.load(f)
    else:
        return {"scanned_files": []}

def save_scanned_files(scanned_files):
    with open(SCANNED_FILES_PATH, "w") as f:
        json.dump(scanned_files, f, indent=2)

# Function to scan directory and subdirectories for txt files
def scan_directory(directory, scanned_files):
    current_run_error_files = []

    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".txt") and file not in scanned_files["scanned_files"]:
                file_path = os.path.join(root, file)

                # Check if the content contains "error" or a stack trace
                with open(file_path, "r") as log_file:
                    content = log_file.read()
                    if "error" in content.lower() or "traceback" in content.lower():
                        current_run_error_files.append(file_path)
                        logger.warning(f"Error detected in file: {file_path}")
                    else:
                        logger.info(f"No errors found in file: {file_path}")

                # Add the file to the list of scanned files
                scanned_files["scanned_files"].append(file)

    # Save scanned files
    save_scanned_files(scanned_files)

    return current_run_error_files

# Function to generate a report and post to Discord webhook
def generate_report_and_notify(error_files):
    if error_files:
        timestamp = time.strftime("%Y%m%d%H%M%S")
        report_directory = "/home/janitor/reports"
        os.makedirs(report_directory, exist_ok=True)
        report_filename = os.path.join(report_directory, f"error_report_{timestamp}.txt")

        with open(report_filename, "w") as report_file:
            report_file.write("List of files with errors in the current run:\n")
            report_file.write("\n".join(error_files))

        logger.info(f"Error report generated: {report_filename}")

        # Mention user in the Discord message
        user_mention = f"<@{USER_ID_TO_MENTION}>"
        
        # Post message to Discord webhook
        discord_message = f"{user_mention} Alert: Errors found in logs. Check error report for details."
        requests.post(DISCORD_WEBHOOK_URL, json={"content": discord_message})
        logger.info("Discord notification sent.")

# Main function
def main():
    logger.info("Script started.")
    log_folder = "/home/janitor/logs"
    scanned_files = load_scanned_files()
    current_run_error_files = scan_directory(log_folder, scanned_files)

    # Check if there are new errors before generating a report and sending a message
    if current_run_error_files:
        generate_report_and_notify(current_run_error_files)
    else:
        logger.info("No new errors found in the current run. Skipping report generation and Discord notification.")

    logger.info("Script completed.")

if __name__ == "__main__":
    main()
