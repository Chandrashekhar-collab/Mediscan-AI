FROM python:3.10-slim-buster

WORKDIR /app

# Install system dependencies for OpenCV
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

# Copy root requirements and install them
COPY ./requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy all project modules needed for the backend
COPY ./backend /app/backend
COPY ./api /app/api
COPY ./database /app/database
COPY ./scripts /app/scripts
COPY ./models /app/models
COPY ./training /app/training

# Copy .env.example to .env for Docker build
COPY ./.env.example /app/.env

# Create uploads directory
RUN mkdir -p /app/uploads

# Expose the port FastAPI runs on
EXPOSE 8000

# Command to run the FastAPI application
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
