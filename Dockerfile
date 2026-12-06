# Dockerfile for SignalScout (uses pre-built frontend)
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy Python requirements and install
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend application
COPY backend/ ./backend/
COPY scripts/ ./scripts/
COPY ml/ ./ml/
COPY models/ ./models/

# Copy built frontend (must be built beforehand with: cd frontend && npm run build)
COPY frontend/dist ./frontend/dist

# Copy configuration files
COPY .env.example .env.example
COPY data/ ./data/

# Create necessary directories
RUN mkdir -p logs data models

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV BACKEND_HOST=0.0.0.0
ENV BACKEND_PORT=8202

# Expose ports
EXPOSE 8202

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8202/api/health || exit 1

# Start the application
CMD ["python", "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8202"]
