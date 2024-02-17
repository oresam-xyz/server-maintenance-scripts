import os
import shutil
import zipfile
import time
import random
import logging
from datetime import datetime, timedelta
from typing import List, Dict
import json 
import requests
import subprocess
import re

class BackupScheduler:
    def __init__(self, config_file_path):
        self.config = self.load_config(config_file_path)
        self.backup_dir = self.config.get("backup_dir")
        self.backups = self.config.get("backups", [])
        self.log_folder = "/home/janitor/logs/backup"
        self.logger = self.setup_logger()

    def create_backup_dump(self):
        # Log the start of the backup dump creation process
        self.logger.info("Backup dump creation process started.")
    
        # Check the timestamp of the previous backup dump within the last week
        prev_dump_folder = self.get_last_backup_dump_folder()
    
        # If there is a dump within the last week, skip the process
        if prev_dump_folder:
            self.logger.info(f"Skipped backup dump creation. Existing dump within the last week: {prev_dump_folder}")
            return
    
        # Create a new backup dump folder
        dump_timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        dump_folder = f"backup_dump_{dump_timestamp}"
        dump_folder_path = os.path.join(self.backup_dir, dump_folder)
    
        try:
            # Collect latest backups (one per backup name, excluding backup_dump)
            latest_backups = self.get_latest_backups()
    
            # Create the dump folder
            os.makedirs(dump_folder_path)
    
            # Copy selected zip folders to the dump folder (ignoring those > 20GB)
            for backup_name, zip_folder in latest_backups.items():
                zip_size_gb = self.get_folder_size_gb(zip_folder)
                if zip_size_gb <= 20:
                    shutil.copy2(zip_folder, dump_folder_path)
                    self.logger.info(f"Copied {zip_folder} to {dump_folder_path}")
                else:
                    self.logger.warning(f"Ignored {zip_folder} (size > 20GB)")
    
            # Create a zip folder from the dump folder
            dump_zip_filepath = os.path.join(self.backup_dir, dump_folder)
            shutil.make_archive(dump_zip_filepath, 'zip', dump_folder_path)
    
            # Delete the dump folder
            shutil.rmtree(dump_folder_path, ignore_errors=True)
            self.logger.info(f"Backup dump folder '{dump_folder_path}' deleted")
    
            # Delete the previous dump zip if it exists
            if prev_dump_folder:
                prev_dump_zip = os.path.join(self.backup_dir, prev_dump_folder)
                os.remove(prev_dump_zip)
                self.logger.info(f"Deleted previous dump zip: {prev_dump_zip}")
    
            # Send a message on Discord
            self.send_discord_message("backup_dump", True)
    
        except Exception as e:
            self.logger.error(f"Error creating backup dump: {str(e)}")
    
        # Log the completion of the backup dump creation process
        self.logger.info("Backup dump creation process completed.")

    
    def get_folder_size_gb(self, folder_path):
        try:
            # Use the du command to get the folder size
            size_in_bytes = int(subprocess.check_output(['du', '-s', folder_path]).split()[0].decode('utf-8'))
            size_gb = size_in_bytes / (1024**2)  # Convert bytes to gigabytes
            return size_gb
        except Exception as e:
            self.logger.error(f"Error getting folder size: {str(e)}")
            return 0

    def get_last_backup_dump_folder(self):
        # Get the timestamp of the last backup dump folder
        dump_folders = [f for f in os.listdir(self.backup_dir) if f.startswith("backup_dump")]
        dump_folders.sort(reverse=True)
    
        for dump_folder in dump_folders:
            # Splitting the folder name to handle ".zip.zip" case
            parts = dump_folder.split('_')
            timestamp_str = parts[-1].replace(".zip", "")
            try:
                timestamp = datetime.strptime(timestamp_str, "%Y%m%d%H%M%S")
                if timestamp >= datetime.now() - timedelta(days=7):
                    return dump_folder
            except ValueError:
                continue  # Ignore invalid timestamps
    
        return None

    def get_latest_backups(self) -> dict:
        # Collect latest backups (one per backup name, excluding backup_dump)
        backup_files = [f for f in os.listdir(self.backup_dir) if not f.startswith("backup_dump")]
        backup_files.sort(reverse=True)

        latest_backups = {}
        for backup_file in backup_files:
            backup_name = backup_file.split('_')[0]
            if backup_name not in latest_backups:
                latest_backups[backup_name] = os.path.join(self.backup_dir, backup_file)

        return latest_backups

    def load_config(self, config_file_path):
        try:
            with open(config_file_path, 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found at: {config_file_path}")
        except json.JSONDecodeError:
            raise ValueError(f"Error decoding JSON in config file: {config_file_path}")

    def setup_logger(self):
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
    
        # Use backup name and timestamp in the log file name
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        log_filename = f"backup_log_{timestamp}.log"
        log_filepath = os.path.join(self.log_folder, log_filename)
    
        os.makedirs(self.log_folder, exist_ok=True)
    
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    
        # File handler for log file
        file_handler = logging.FileHandler(log_filepath)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
        # Console handler for logging to the console
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        return logger

    def create_backup(self, backup_config):
        backup_name = backup_config["name"]
        source_directories = backup_config["source_directories"]
        retention_count = backup_config["retention_count"]
        schedule = backup_config["schedule"]
    
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        unique_chars = self.generate_random_chars()
        backup_folder = f"{backup_name}_{unique_chars}_{timestamp}"
        temp_folder = os.path.join(self.backup_dir, backup_folder)
        zip_filename = f"{backup_folder}"
        zip_filepath = os.path.join(self.backup_dir, zip_filename)
    
        try:
            self.logger.info(f"Creating temporary backup folder: {temp_folder}")
            os.makedirs(temp_folder)
    
            for source_dir in source_directories:
                shutil.copytree(source_dir, os.path.join(temp_folder, os.path.basename(source_dir)))
                self.logger.info(f"Copied {source_dir} to {temp_folder}")
    
            self.logger.info(f"Zipping the backup: {zip_filepath}")
            shutil.make_archive(zip_filepath, 'zip', temp_folder)
    
            self.cleanup_old_backups(backup_name)
            self.logger.info(f"Backup '{backup_name}' created successfully: {zip_filename}")

            # Send message to Discord webhook
            self.send_discord_message(backup_name)
    
        except Exception as e:
            self.logger.error(f"Error creating backup for '{backup_name}': {str(e)}")
        finally:
            shutil.rmtree(temp_folder, ignore_errors=True)
            self.logger.info(f"Temporary backup folder '{temp_folder}' deleted")

    def get_backups_by_name(self, backup_name):
        backup_files = []
        for file_name in os.listdir(self.backup_dir):
            if backup_name in file_name:
                backup_files.append(file_name)

        return backup_files

    def get_retention_count(self, backup_name):
        for backup_config in self.config["backups"]:
            if backup_config["name"] == backup_name:
                return backup_config["retention_count"]

        # Default retention count if not found in the configuration
        return 1  # Change this default value as needed

    def send_discord_message(self, message, mention=False):
        # Discord webhook URL
        discord_webhook_url = "https://discord.com/api/webhooks/1206500858678878239/BH_rLR5PJuScfQmzK0uYZZ2ZsUnVfQiaeL-m4V-hTjVG4ld_0BnJtExnfU9HcdB6Jt4r"

        # Mention string if mention is True
        mention_str = "<@1117853417554067509>" if mention else ""

        # Construct the payload
        payload = {
            "content": f"{mention_str} {message}"
        }

        # Send the HTTP POST request to the Discord webhook
        try:
            response = requests.post(discord_webhook_url, json=payload)
            response.raise_for_status()
            self.logger.info("Discord message sent successfully.")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error sending Discord message: {str(e)}")

    def generate_random_chars(self, length=8):
        return ''.join(random.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(length))

    def delete_backup(self, backup_name):
        backup_path = os.path.join(self.backup_dir, backup_name)

        try:
            if os.path.isdir(backup_path):
                os.rmdir(backup_path)
                self.logger.info(f"Deleted old backup: {backup_name}")
            elif os.path.isfile(backup_path):
                os.remove(backup_path)
                self.logger.info(f"Deleted old backup: {backup_name}")
            else:
                self.logger.warning(f"Could not find backup for deletion: {backup_name}")
        except Exception as e:
            self.logger.error(f"Error deleting old backup {backup_name}: {e}")

    def cleanup_old_backups(self, backup_name):
        backups = self.get_backups_by_name(backup_name)
        total_backups = len(backups)
        retention_count = self.get_retention_count(backup_name)
    
        if total_backups > retention_count:
            backups_to_delete = backups[retention_count:]
            for backup in backups_to_delete:
                try:
                    self.delete_backup(backup)
                    self.logger.info(f"Deleted old backup: {backup}")
                except Exception as e:
                    self.logger.error(f"Error deleting old backup {backup}: {e}")
    
            self.logger.info(f"Cleanup process completed for {len(backups_to_delete)} backups of {backup_name}")
        
    def get_backup_timestamp(self, backup_name):
        # Extract timestamp from the backup name
        timestamp_str = re.search(r'\d{14}', backup_name)
        if timestamp_str:
            return datetime.strptime(timestamp_str.group(), "%Y%m%d%H%M%S")
        else:
            return datetime.min  # Default to the minimum datetime if timestamp not found

    def run(self):
        for backup_config in self.backups:
            schedule = backup_config["schedule"]
            last_backup_timestamp = self.get_last_backup_timestamp(backup_config["name"])
    
            if self.should_create_backup(schedule, last_backup_timestamp):
                start_time = time.time()
                self.create_backup(backup_config)
                end_time = time.time()
                elapsed_time = round(end_time - start_time, 2)
                self.logger.info(f"Total time elapsed for '{backup_config['name']}' backup: {elapsed_time} seconds")
            else:
                self.logger.info(f"Skipped '{backup_config['name']}' backup because it's not time to run based on the schedule.")


    def should_create_backup(self, schedule, last_backup_timestamp):
        current_time = datetime.now()
    
        if schedule == "daily":
            return (current_time - last_backup_timestamp).days >= 1
        elif schedule == "weekly":
            return (current_time - last_backup_timestamp).days >= 7
        elif schedule == "monthly":
            return (current_time - last_backup_timestamp).days >= 30
        else:
            return False

    def is_daily_backup_needed(self, last_backup_timestamp):
        return (datetime.now() - last_backup_timestamp).days >= 1

    def is_weekly_backup_needed(self, last_backup_timestamp):
        return (datetime.now() - last_backup_timestamp).days >= 7

    def is_monthly_backup_needed(self, last_backup_timestamp):
        return (datetime.now() - last_backup_timestamp).days >= 30

    def get_last_backup_timestamp(self, backup_name):
        backups = [f for f in os.listdir(self.backup_dir) if backup_name in f]
        backups.sort(reverse=True)

        if backups:
            last_backup_filename = backups[0]
            try:
                timestamp_str = last_backup_filename.split('_')[-1].split('.')[0]
                return datetime.strptime(timestamp_str, "%Y%m%d%H%M%S")
            except ValueError:
                # Handle the case where the filename format is unexpected
                self.logger.warning(f"Unexpected timestamp format in filename '{last_backup_filename}'. Using default timestamp.")
                return datetime.min
        else:
            return datetime.min


if __name__ == "__main__":
    config_file_path = "/home/janitor/scripts/backup/backup_config.json"

    backup_scheduler = BackupScheduler(config_file_path)
    backup_scheduler.run()
    backup_scheduler.create_backup_dump()
