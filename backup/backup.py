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

class BackupScheduler:
    def __init__(self, config_file_path):
        self.config = self.load_config(config_file_path)
        self.backup_dir = self.config.get("backup_dir")
        self.backups = self.config.get("backups", [])
        self.log_folder = "/home/janitor/logs/backup"
        self.logger = self.setup_logger()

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
        zip_filename = f"{backup_folder}.zip"
        zip_filepath = os.path.join(self.backup_dir, zip_filename)
    
        try:
            self.logger.info(f"Creating temporary backup folder: {temp_folder}")
            os.makedirs(temp_folder)
    
            for source_dir in source_directories:
                shutil.copytree(source_dir, os.path.join(temp_folder, os.path.basename(source_dir)))
                self.logger.info(f"Copied {source_dir} to {temp_folder}")
    
            self.logger.info(f"Zipping the backup: {zip_filepath}")
            shutil.make_archive(zip_filepath, 'zip', temp_folder)
    
            self.cleanup_old_backups(backup_name, retention_count)
            self.logger.info(f"Backup '{backup_name}' created successfully: {zip_filename}")

            # Send message to Discord webhook
            self.send_discord_message(backup_name)
    
        except Exception as e:
            self.logger.error(f"Error creating backup for '{backup_name}': {str(e)}")
        finally:
            shutil.rmtree(temp_folder, ignore_errors=True)
            self.logger.info(f"Temporary backup folder '{temp_folder}' deleted")


    def send_discord_message(self, backup_name):
        discord_user_id = 1117853417554067509
        webhook_url = "https://discord.com/api/webhooks/1206500858678878239/BH_rLR5PJuScfQmzK0uYZZ2ZsUnVfQiaeL-m4V-hTjVG4ld_0BnJtExnfU9HcdB6Jt4r"

        if webhook_url:
            message = f"<@{discord_user_id}> {backup_name} created!"
            data = {"content": message}

            response = requests.post(webhook_url, json=data)

            if response.status_code == 204:
                self.logger.info(f"Discord message sent successfully for '{backup_name}'.")
            else:
                self.logger.error(f"Failed to send Discord message for '{backup_name}'. HTTP status code: {response.status_code}")
        else:
            self.logger.warning("Discord webhook URL not provided. Skipping Discord message.")

    def generate_random_chars(self, length=8):
        return ''.join(random.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(length))

    def cleanup_old_backups(self, backup_name, retention_count):
        backup_files = [f for f in os.listdir(self.backup_dir) if backup_name in f]
        backup_files.sort(reverse=True)
    
        if len(backup_files) > retention_count:
            backups_to_delete = backup_files[retention_count:]
            for backup_to_delete in backups_to_delete:
                backup_path = os.path.join(self.backup_dir, backup_to_delete)
                try:
                    os.remove(backup_path)
                    self.logger.info(f"Deleted old backup: {backup_to_delete}")
                except Exception as e:
                    self.logger.error(f"Error deleting old backup {backup_to_delete}: {str(e)}")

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
