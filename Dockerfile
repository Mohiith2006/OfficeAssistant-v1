FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install git+https://github.com/meta-internal/openenv.git  # Or the public repo link

# Copy source code
COPY . .

# Set environment variable for OpenAI/HF
ENV HF_TOKEN=""

# Command to run the validation check or start the service
CMD ["openenv", "validate", "env.py"]
