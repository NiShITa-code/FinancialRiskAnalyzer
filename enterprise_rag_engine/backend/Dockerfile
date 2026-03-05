FROM python:3.10-slim

WORKDIR /app

# Copy requirement list
COPY requirements.txt .

# Install dependencies
# We install build-essential for ChromaDB/hnswlib compilation if needed
RUN apt-get update && apt-get install -y build-essential \
    && pip install --no-cache-dir -r requirements.txt \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy the backend code and local database
COPY backend/ ./backend/
COPY mlops/ ./mlops/
# Exposing the db directly in this basic example
COPY chroma_db/ ./chroma_db/ 
COPY raw_data/ ./raw_data/

ENV PYTHONPATH=/app

# Expose FastAPI port
EXPOSE 8000

CMD ["uvicorn", "backend.server:app", "--host", "0.0.0.0", "--port", "8000"]
