FROM python:3.13-slim

WORKDIR /app

# Install system dependencies if any (none needed for basic RAG yet)

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose port
EXPOSE 8000

# Run command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
