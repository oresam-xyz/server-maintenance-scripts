import subprocess
import random
import time
import os

# Define the log directory and file path
log_directory = '/home/janitor/logs/ufw_service'
os.makedirs(log_directory, exist_ok=True)
log_file = f'{log_directory}/ufw_service_{random.randint(10000, 99999)}_{int(time.time())}.log'

# Initialize an empty list to store log entries
log_entries = []

# Get the list of currently allowed ports and save them
def save_current_allowed_ports():
    ufw_show_output = subprocess.check_output(['ufw', 'status', 'verbose'], universal_newlines=True)
    allowed_ports = [line.split()[-1] for line in ufw_show_output.splitlines() if line.startswith('ALLOW')]
    log_entries.append('Current Allowed Ports:')
    for port in allowed_ports:
        log_entries.append(f'ufw delete allow {port}')  # Save current allowed ports
    return allowed_ports

# Get the list of ports from running Docker containers
def get_docker_container_ports():
    docker_ps_output = subprocess.check_output(['docker', 'ps', '--format', '{{.Ports}}'], universal_newlines=True)
    container_ports = []
    for line in docker_ps_output.splitlines():
        ports = line.strip().split(', ')
        for port in ports:
            if '->' in port:
                container_ports.append(port.split('->')[0].split(':')[-1])
    return container_ports

# Define the manual entries and docker container ports
# ssh, webmin, syncthing 
manual_entries = ['ssh', '10000', '8384']
docker_ports = get_docker_container_ports()

# Save current allowed ports and reset the firewall
current_allowed_ports = save_current_allowed_ports()
log_entries.append('ufw reset --force')  # Add the --force option

# Write the new list of ports and allow them
log_entries.append('New Allowed Ports:')
for entry in manual_entries + docker_ports:
    log_entries.append(f'ufw allow {entry}')

# Allow new ports
for entry in manual_entries + docker_ports:
    subprocess.call(['ufw', 'allow', entry])

# Reload the firewall to apply changes
subprocess.call(['ufw', 'reload'])
log_entries.append('ufw reload')

# Write all log entries to the log file
with open(log_file, 'a') as f:
    f.write('\n'.join(log_entries))

# Print updates on progress
print('Current Allowed Ports:')
print(current_allowed_ports)
print('Docker Container Ports:')
print(docker_ports)
print('New Allowed Ports:')
print(manual_entries + docker_ports)
print(f'Log file created: {log_file}')
