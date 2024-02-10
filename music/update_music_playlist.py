import os
import subprocess

# Define the owner and group
owner = "janitor"
group = "janitor"

# Define the main music folder path
main_folder = '/home/janitor/data/music'

# Function to generate a list of music files in a directory and its subdirectories
def get_music_files(directory):
    music_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(".mp3"):
                music_files.append(os.path.abspath(os.path.join(root, file)))
    return music_files

# Get a list of all subdirectories within the main folder
subfolders = [f.path for f in os.scandir(main_folder) if f.is_dir() and not f.name.startswith('.stfolder')]

for subfolder in subfolders:
    # Create a playlist for each subfolder
    playlist_name = os.path.basename(subfolder) + '.m3u'
    playlist_path = os.path.join(subfolder, playlist_name)

    # Get the list of music files in the subfolder and its subdirectories
    music_files = get_music_files(subfolder)

    # Create the .m3u playlist file and write the full file system path
    with open(playlist_path, 'w') as m3u_file:
        for music_file in music_files:
            m3u_file.write(music_file + '\n')

    # Change the owner and group of files in the subfolder
    subprocess.run(["chown", f"{owner}:{group}", "-R", subfolder])

    print(f"Playlist '{playlist_name}' has been created in '{subfolder}'.")

# Change the owner and group of the main folder
subprocess.run(["chown", f"{owner}:{group}", "-R", main_folder])
