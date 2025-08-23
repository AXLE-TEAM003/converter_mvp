
# Use official Python image
FROM python:3.11-slim

# Install LibreOffice and required libraries
RUN apt-get update && \
    apt-get install -y libreoffice libreoffice-writer libreoffice-calc libreoffice-impress \
                       libsm6 libxext6 libxrender1 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app
COPY . .

# Expose port
ENV PORT=10000
EXPOSE $PORT

# Start the app
CMD ["uvicorn", "converter.app.main:app", "--host", "0.0.0.0", "--port", "10000"]
