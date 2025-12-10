# Use a Python slim image
FROM python:3.13-slim

# Install system dependencies for OpenCV and git
RUN apt-get update && \
    apt-get install -y git libgl1 libglib2.0-0 build-essential && \
    rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app

# Upgrade pip and install dependencies (use only wheels to avoid Rust compilation)
RUN pip install --upgrade pip setuptools wheel
RUN pip install --only-binary=:all: -r requirements.txt

# Expose port for Render (Streamlit default 8501 or your app port)
EXPOSE 5000

# Run the app
CMD ["python", "main.py"]
