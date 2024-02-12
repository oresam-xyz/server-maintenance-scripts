import os
import shutil
import zipfile
import requests
from datetime import datetime

def find_latest_backups(directory):
    backups = [f for f in os.listdir(directory) if f.endswith('.zip')]
    backups.sort(reverse=True)
    latest_backups = {}
    
    for backup in backups:
        parts = backup.split('_')
        backup_name = parts[0]
        timestamp = parts[-1].split('.')[0]
        
        if backup_name not in latest_backups:
            latest_backups[backup_name] = backup

    return latest_backups

def create_backup_dump(temp_folder, latest_backups):
    os.makedirs(temp_folder, exist_ok=True)
    
    for backup_name, latest_backup in latest_backups.items():
        backup_path = os.path.join(directory, latest_backup)
        shutil.copy(backup_path, temp_folder)

def zip_temp_folder(temp_folder, output_zip):
    with zipfile.ZipFile(output_zip, 'w') as zipf:
        for root, _, files in os.walk(temp_folder):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_folder)
                zipf.write(file_path, arcname=arcname)

def notify_discord(webhook_url, user_id, content):
    payload = {'content': f'<@{user_id}> {content}'}
    requests.post(webhook_url, json=payload)

if __name__ == "__main__":
    directory = "/usr/backups"
    temp_folder = f"backup_dump_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    output_zip = f"{temp_folder}.zip"
    webhook_url = "https://discord.com/api/webhooks/1206500858678878239/BH_rLR5PJuScfQmzK0uYZZ2ZsUnVfQiaeL-m4V-hTjVG4ld_0BnJtExnfU9HcdB6Jt4r"
    user_id = 1117853417554067509
    
    latest_backups = find_latest_backups(directory)
    
    if latest_backups:
        create_backup_dump(temp_folder, latest_backups)
        zip_temp_folder(temp_folder, output_zip)
        shutil.rmtree(temp_folder)
        
        notify_discord(webhook_url, user_id, "Backup dump created successfully!")
    else:
        print("No backups found.")
