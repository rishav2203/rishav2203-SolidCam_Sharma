# Base image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Create required directories
RUN mkdir -p /app/data /app/embeddings/faiss_index /app/database

# Expose ports
EXPOSE 5000
EXPOSE 8501

# Startup command
CMD ["sh", "-c", "python database/init_db.py && \
     python embeddings/create_embeddings.py && \
     python app/main.py & \
     streamlit run frontend/app.py"]