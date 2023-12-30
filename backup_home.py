import shutil
import zipfile
import os
import datetime
import random

# Define the source directories and file types to ignore
source_directories = [
	'/home/janitor/services',
	'/home/janitor/scripts'
	# '/home/janitor/logs'
]
ignore_file_types = ['.mp3']
folder_marker = 'backup_home'  # You can change this to your desired marker
retention_count = 5  # Number of backups to retain
backup_dir = '/usr/backups' # Directory where backups will be stored

# Function to create a backup
def create_backup():
    unique_string = ''.join(random.choice('0123456789ABCDEF') for _ in range(6))
    timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    backup_name = f'{folder_marker}_{unique_string}_{timestamp}'
    backup_folder = os.path.join(backup_dir, backup_name)
    os.makedirs(backup_folder)

    for source_dir in source_directories:
        shutil.copytree(source_dir, os.path.join(backup_folder, os.path.basename(source_dir)),
                        ignore=shutil.ignore_patterns(*ignore_file_types))

    # Create a zip archive of the backup
    backup_path = os.path.join(backup_dir, f'{backup_name}.zip')

    with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(backup_folder):
            for file in files:
                file_path = os.path.join(root, file)
                zipf.write(file_path, os.path.relpath(file_path, backup_folder))

    # Remove the temporary backup folder
    shutil.rmtree(backup_folder)

    return backup_name

# Function to log messages
def log_message(message):
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f'[{timestamp}] {message}')

# Function to delete old backups based on retention_count
def delete_old_backups():
    backups = [d for d in os.listdir(backup_dir) if d.startswith(folder_marker)]
    if len(backups) > retention_count:
        backups_with_timestamp = [(backup, int(backup.split('_')[-1].split('.')[0])) for backup in backups]
        backups_with_timestamp.sort(key=lambda x: x[1])  # Sort by timestamp
        for backup, _ in backups_with_timestamp[:-retention_count]:
            backup_path = os.path.join(backup_dir, backup)
            if os.path.exists(backup_path):
                os.remove(backup_path)
                log_message(f'Deleted old backup: {backup}')

# Log the start of the backup
log_message('Starting the backup process')

# Create a new backup
backup_name = create_backup()

# Delete old backups if retention_count is exceeded
delete_old_backups()

log_message(f'Backup created: {backup_name}')
