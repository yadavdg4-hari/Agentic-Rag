# Basic RAG Q&A System

A simple retrieval-augmented generation (RAG) system built with FastAPI, LangChain, FAISS, and **Ollama**.

## Features
- **Upload PDF**: Ingests PDF documents, splits them into chunks, and indexes them.
- **Ask Questions**: Uses local **Llama 3** (via Ollama) to answer questions based on the uploaded content.
- **Dockerized**: Easy to run anywhere.
- **CI/CD**: Automated testing and build pipelines.

## Requirements
- Python 3.13+
- Docker (optional)
- [Ollama](https://ollama.com) installed locally
- Models pulled: `ollama pull llama3.2:3b` and `ollama pull nomic-embed-text`

## Setup & Running

### 1. Environment Variables
No API keys are required for Ollama! The default configuration works out of the box (`http://localhost:11434`).


### 2. Local Development
```bash
# Create venv
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell

# Install dependencies
pip install -r requirements.txt

# Run server
fastapi run app/main.py
```
Visit http://127.0.0.1:8000/docs to interact with the API.

## API Usage

### Upload a Document
- **POST** `/upload`
- Body: `file` (PDF)

### Ask a Question
- **POST** `/ask`
- Body: `{"question": "What is this document about?"}`

## Evaluation
Run the automated quality assessment to grade the system:
```bash
python evaluate_rag.py
```

## Testing
```bash
pytest
```
