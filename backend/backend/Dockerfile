# Use a slim Python image
FROM python:3.10-slim

# Install system dependencies:
# 1. Tesseract OCR for text extraction
# 2. libgl1 and libglib2.0 for OpenCV (used in ML processing)
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
# Using --no-cache-dir to keep the image small
# We use the CPU-only version of torch to stay within Render's RAM limits (512MB)
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Create necessary directories for storage (though Render disks are ephemeral)
RUN mkdir -p data/temp_scans data/medicines data/skin_images data/eye_images data/tongue_images data/nail_images

# Expose the port FastAPI will run on
EXPOSE 8000

# Run the application using uvicorn
# Use 0.0.0.0 to allow external connections
# Render provides the PORT environment variable
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
