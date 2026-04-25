import os
import subprocess
import requests
import time


def post_to_discord_webhook(webhook_url, message):
    payload = {"content": message}
        requests.post(webhook_url, json=payload)


        def clone_or_update_repositories(repo_links, target_folder, webhook_url=None):
            # Create target folder if it doesn't exist
                if not os.path.exists(target_folder):
                        os.makedirs(target_folder)

                            # Loop through each repository link
                                for repo_link in repo_links:
                                        # Extract repository name from the link
                                                repo_name = repo_link.split('/')[-1].rstrip('.git')

                                                        # Construct the target path for cloning
                                                                target_path = os.path.join(target_folder, repo_name)

                                                                        # Check if the target directory exists
                                                                                if os.path.exists(target_path):
                                                                                            update_command = f'cd {target_path} && git pull'
                                                                                                        subprocess.run(update_command, shell=True)
                                                                                                                    print(f"Repository '{repo_name}' updated at '{target_path}'")
                                                                                                                            else:
                                                                                                                                        clone_command = f'git clone {repo_link} {target_path}'
                                                                                                                                                    subprocess.run(clone_command, shell=True)
                                                                                                                                                                print(f"Repository '{repo_name}' cloned to '{target_path}'")

                                                                                                                                                                        time.sleep(2)

                                                                                                                                                                            post_to_discord_webhook(webhook_url, "Updated repositories.")


                                                                                                                                                                            if __name__ == "__main__":
                                                                                                                                                                                gl_token = os.environ.get("GL_TOKEN", "")

                                                                                                                                                                                    repo_links = [
                                                                                                                                                                                            f"https://oauth2:{gl_token}@gitlab.com/catchimon/main/catchimon-server.git",
                                                                                                                                                                                                    f"https://oauth2:{gl_token}@gitlab.com/catchimon/legacy/monsterhunt.git",
                                                                                                                                                                                                            f"https://oauth2:{gl_token}@gitlab.com/catchimon/legacy/monsterhunt-ts.git",
                                                                                                                                                                                                                    f"https://oauth2:{gl_token}@gitlab.com/Sandy9229-projects/server-maintenance-scripts.git",
                                                                                                                                                                                                                            f"https://oauth2:{gl_token}@gitlab.com/Sandy9229-projects/statement-processor.git",
                                                                                                                                                                                                                                    f"https://oauth2:{gl_token}@gitlab.com/watering-controller/WateringController.git"
                                                                                                                                                                                                                                        ]

                                                                                                                                                                                                                                            target_folder = "/home/janitor/data/git"

                                                                                                                                                                                                                                                webhook_url = "https://discord.com/api/webhooks/1206500858678878239/BH_rLR5PJuScfQmzK0uYZZ2ZsUnVfQiaeL-m4V-hTjVG4ld_0BnJtExnfU9HcdB6Jt4r"

                                                                                                                                                                                                                                                    clone_or_update_repositories(repo_links, target_folder, webhook_url)
                                                                                                                                                                                                                                                    