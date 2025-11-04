FROM python:3.13-slim

# Install system dependencies for OpenCV and git
RUN apt-get update && \
    apt-get install -y git libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app

# Upgrade pip and install dependencies
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Expose port if needed (example: 8000)
EXPOSE 8000

# Run the app
CMD ["python", "main.py"]
