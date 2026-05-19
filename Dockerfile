FROM python:3.11-slim

WORKDIR /app

# Install dependencies first for layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

EXPOSE 8000 8501

# Default: run the FastAPI backend. Overridden in docker-compose for the dashboard service.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
