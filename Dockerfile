FROM python:3.11-slim

WORKDIR /app

# Ensure logs are visible in docker logs
ENV PYTHONUNBUFFERED=1

# Copy the server script
COPY src/server.py .

# Expose the Telnet port
EXPOSE 2323

# Run the server
CMD ["python", "server.py"]
