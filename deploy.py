import os
from huggingface_hub import HfApi

api = HfApi()
token = os.environ.get("HF_TOKEN")
repo_id = "Mohii1603/OfficeAssistant-v1"

print("Creating Space...")
try:
    api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="docker", token=token, exist_ok=True)
    print("Space created or already exists.")
except Exception as e:
    print(f"Failed to create space: {e}")

files_to_upload = [
    "env.py",
    "schema.py",
    "openenv.yaml",
    "baseline.py",
    "Dockerfile",
    "requirements.txt",
    "README.md",
]

print("Uploading files individually...")
for f in files_to_upload:
    try:
        api.upload_file(
            path_or_fileobj=f,
            path_in_repo=f,
            repo_id=repo_id,
            repo_type="space",
            token=token,
            commit_message=f"Upload {f}"
        )
        print(f"Uploaded {f}")
    except Exception as e:
        print(f"Failed to upload {f}: {e}")

print("Upload complete!")
print(f"Your space is live at: https://huggingface.co/spaces/{repo_id}")
