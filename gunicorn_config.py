"""Gunicorn configuration for PSEDS production deployment"""
import multiprocessing

# Bind to all interfaces for production, but you should use a reverse proxy in front
bind = "0.0.0.0:8000"

# Number of worker processes
workers = multiprocessing.cpu_count() * 2 + 1

# Worker class to use
worker_class = 'sync'

# Timeout for worker processes
timeout = 120

# Maximum number of simultaneous clients
max_requests = 1000
max_requests_jitter = 50

# Process naming
proc_name = 'pseds_gunicorn'

# Logging
accesslog = 'logs/access.log'
errorlog = 'logs/error.log'
loglevel = 'info'

# SSL (uncomment and modify if using HTTPS directly through Gunicorn)
# keyfile = 'path/to/keyfile'
# certfile = 'path/to/certfile'