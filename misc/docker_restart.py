import subprocess
import datetime
import os
import glob

log_directory = "/home/janitor/logs/docker"
container_name_ignore_list = ["invidious_invidious_1"]  # List of container names to always restart

def log_container_restart(container_id, container_status, time_elapsed):
    log_filename = f"{log_directory}/restart_service_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    with open(log_filename, "a") as log_file:
        log_file.write(f"Container ID: {container_id}\n")
        log_file.write(f"Container Status: {container_status}\n")
        log_file.write(f"Running for: {time_elapsed}\n")

def cleanup_old_logs():
    log_files = glob.glob(f"{log_directory}/restart_service_*")
    log_files.sort()

    if len(log_files) > 10:
        files_to_remove = log_files[:len(log_files) - 10]

        for file_to_remove in files_to_remove:
            os.remove(file_to_remove)

def restart_containers():
    current_time = datetime.datetime.now()

    # Get a list of all containers (running and stopped) using the "docker ps -a" command
    docker_ps_output = subprocess.check_output(["docker", "ps", "-a", "--format", "{{.ID}} {{.Status}} {{.Names}}"]).decode("utf-8").strip().split("\n")

    for line in docker_ps_output:
        parts = line.split()

        # Check if the line contains at least three elements (container ID, status, and name)
        if len(parts) < 3:
            continue

        container_id, container_status, container_name = parts[:3]  # Take the first three elements

        # Get the container's creation timestamp using the "docker inspect" command
        created_at = subprocess.check_output(["docker", "inspect", "--format", "{{.State.StartedAt}}", container_id]).decode("utf-8").strip()

        created_time = datetime.datetime.fromisoformat(created_at[:-1])
        time_elapsed = current_time - created_time

        # Check if the container has been running for >= 2 days or is in the container_name_ignore_list
        if time_elapsed >= datetime.timedelta(days=2) or container_name in container_name_ignore_list:
            print(f"Restarting container {container_name} (Status: {container_status}, Running for: {time_elapsed})")
            try:
                subprocess.check_call(["docker", "restart", container_id])
            except subprocess.CalledProcessError as e:
                error_message = e.output.decode("utf-8") if e.output else "No error message available"
                print(f"Failed to restart container {container_name}: {error_message}")
                log_container_restart(container_id, container_status, time_elapsed)

    cleanup_old_logs()

if __name__ == "__main__":
    if not os.path.exists(log_directory):
        os.makedirs(log_directory)

    restart_containers()
