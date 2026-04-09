import sys
from huggingface_hub import HfApi

print("Starting deployment...")
import os
api = HfApi()
token = os.environ.get("HF_TOKEN")
repo_id = "Mohii1603/OfficeAssistant-v1"

print("Uploading files via folder_path with allow_patterns...")
api.upload_folder(
    folder_path=".",
    repo_id=repo_id,
    repo_type="space",
    token=token,
    allow_patterns=["env.py", "schema.py", "openenv.yaml", "inference.py", "server/app.py", "openenv.py", "pyproject.toml", "uv.lock", "Dockerfile", "requirements.txt", "README.md", "simulation_log.md"]
)
print("SUCCESS! Deployed safely.")
