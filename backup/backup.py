import shutil
import zipfile
import os
import datetime
import random
import json

def load_config():
    with open('backup_config.json', 'r') as config_file:
        return json.load(config_file)

def create_backup(config):
    for backup_config in config['backups']:
        log_message(f'Starting backup process for: {backup_config["name"]}')
        try:
            if should_create_backup(backup_config):
                unique_string = ''.join(random.choice('0123456789ABCDEF') for _ in range(6))
                timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
                backup_name = f'{backup_config["name"]}_{unique_string}_{timestamp}'
                backup_folder = os.path.join(config['backup_dir'], backup_name)

                log_message(f'Creating backup folder: {backup_folder}')
                os.makedirs(backup_folder)

                for source_dir in backup_config['source_directories']:
                    log_message(f'Copying contents from {source_dir} to {backup_folder}')
                    shutil.copytree(source_dir, os.path.join(backup_folder, os.path.basename(source_dir)),
                                    ignore=shutil.ignore_patterns(*backup_config['ignore_file_types']))

                backup_path = os.path.join(config['backup_dir'], f'{backup_name}.zip')

                with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for root, dirs, files in os.walk(backup_folder):
                        for file in files:
                            file_path = os.path.join(root, file)
                            zipf.write(file_path, os.path.relpath(file_path, backup_folder))

                shutil.rmtree(backup_folder)
                log_message(f'Backup creation successful: {backup_path}')
            else:
                log_message(f'No new backup needed for: {backup_config["name"]}')
        except Exception as e:
            log_message(f'Error during backup process for {backup_config["name"]}: {str(e)}', level='error')

def delete_old_backups(config):
    for backup_config in config['backups']:
        try:
            backups = [d for d in os.listdir(config['backup_dir']) if d.startswith(backup_config['name'])]
            if len(backups) > backup_config['retention_count']:
                backups_with_timestamp = [(backup, int(backup.split('_')[-1].split('.')[0])) for backup in backups]
                backups_with_timestamp.sort(key=lambda x: x[1])
                for backup, _ in backups_with_timestamp[:-backup_config['retention_count']]:
                    backup_path = os.path.join(config['backup_dir'], backup)
                    if os.path.exists(backup_path):
                        os.remove(backup_path)
                        log_message(f'Deleted old backup for {backup_config["name"]}: {backup}')
        except Exception as e:
            log_message(f'Error during deletion of old backups for {backup_config["name"]}: {str(e)}', level='error')

def log_message(message, level='info'):
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f'[{timestamp}] [{level.upper()}] {message}'
    print(log_entry)

def main():
    log_message('Starting the backup process')
    try:
        config = load_config()
        create_backup(config)
        delete_old_backups(config)
        log_message('Backup process completed')
    except Exception as e:
        log_message(f'Error during backup process: {str(e)}', level='error')

if __name__ == "__main__":
    main()
