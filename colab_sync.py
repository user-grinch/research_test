import os
import subprocess
import sys

def in_colab():
    try:
        import google.colab
        return True
    except ImportError:
        return False

def load_env(filepath="/content/.env"):
    """
    Simple parser to load .env file into os.environ
    """
    if not os.path.exists(filepath):
        print(f"Error: {filepath} not found.")
        print("Please upload your .env file containing GITHUB_TOKEN, GITHUB_USER, and GITHUB_EMAIL before running this cell.")
        sys.exit(1)
        
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                key, val = line.split('=', 1)
                os.environ[key.strip()] = val.strip().strip('"\'')

def setup_environment(repo_name="research_test"):
    """
    Clones the repository if running in Colab and sets the working directory.
    Uses credentials from the .env file.
    """
    if not in_colab():
        print("Not running in Google Colab. Skipping repository setup.")
        return

    # Load environment variables from .env
    load_env()

    token = os.environ.get('GITHUB_TOKEN')
    username = os.environ.get('GITHUB_USER')
    
    if not token or not username:
        print("Error: GITHUB_TOKEN and GITHUB_USER must be defined in the .env file.")
        sys.exit(1)

    repo_path = f"/content/{repo_name}"
    
    if not os.path.exists(repo_path):
        print(f"Cloning repository into {repo_path}...")
        repo_url = f"https://{username}:{token}@github.com/{username}/{repo_name}.git"
        result = subprocess.run(["git", "clone", repo_url, repo_path], capture_output=True, text=True)
        if result.returncode != 0:
            print("Failed to clone repository:")
            print(result.stderr)
            sys.exit(1)
        print("Repository cloned successfully.")
    else:
        print(f"Repository already exists at {repo_path}.")
        
    # Change working directory so all relative paths work
    os.chdir(repo_path)
    print(f"Current working directory set to: {os.getcwd()}")


def push_to_github(commit_message="Update from Colab"):
    """
    Adds all changed files, commits, and pushes them back to the repository.
    """
    if not in_colab():
        print("Not running in Google Colab. Skipping push.")
        return

    email = os.environ.get('GITHUB_EMAIL')
    username = os.environ.get('GITHUB_USER')
    token = os.environ.get('GITHUB_TOKEN')
    
    if not email or not username or not token:
        print("Error: Make sure GITHUB_EMAIL, GITHUB_USER, and GITHUB_TOKEN are set in your .env file.")
        return

    print("Configuring git...")
    subprocess.run(["git", "config", "--global", "user.email", email])
    subprocess.run(["git", "config", "--global", "user.name", username])
    
    # Configure the remote with the token for pushing
    remote_url = f"https://{username}:{token}@github.com/{username}/research_test.git"
    subprocess.run(["git", "remote", "set-url", "origin", remote_url])

    print("Staging files...")
    subprocess.run(["git", "add", "."])

    print("Committing files...")
    commit_res = subprocess.run(["git", "commit", "-m", commit_message], capture_output=True, text=True)
    
    if "nothing to commit" in commit_res.stdout:
        print("No changes to commit.")
        return
        
    print("Pushing to GitHub...")
    push_res = subprocess.run(["git", "push", "origin", "main"], capture_output=True, text=True)
    
    if push_res.returncode == 0:
        print("Successfully pushed changes to GitHub!")
    else:
        print("Failed to push changes:")
        print(push_res.stderr)
