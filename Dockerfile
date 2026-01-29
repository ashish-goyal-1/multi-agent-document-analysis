# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the current directory contents into the container at /app
COPY . .

# Expose port 8000 for the MCP Server
EXPOSE 8000

# Define environment variable for unbuffered output
ENV PYTHONUNBUFFERED=1

# By default, run the MCP Server.
# To run the client, the user can override the entrypoint or use `docker exec`.
CMD ["uvicorn", "mcp_server.main:app", "--host", "0.0.0.0", "--port", "8000"]
