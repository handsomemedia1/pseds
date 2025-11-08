# Use Python 3.11 as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    powershell \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements files
COPY requirements.txt requirements-dev.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt gunicorn

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data/baselines data/logs data/models

# Expose port
EXPOSE 8000

# Start the application
CMD ["gunicorn", "--config", "gunicorn_config.py", "src.python.api_server:app"]