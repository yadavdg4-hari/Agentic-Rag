from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import AsyncMock, patch

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "Welcome" in response.json()["message"]

@patch("app.services.rag.add_documents_to_index", new_callable=AsyncMock)
@patch("app.services.document.process_pdf", new_callable=AsyncMock)
def test_upload_document_success(mock_process, mock_add):
    # Mock return values
    mock_process.return_value = ["chunk1"]
    mock_add.return_value = None
    
    # Create fake PDF content
    files = {"file": ("test.pdf", b"%PDF-1.4...", "application/pdf")}
    
    response = client.post("/upload", files=files)
    assert response.status_code == 200
    assert response.json()["message"] == "File processed successfully"
    assert response.json()["chunks"] == 1

def test_upload_invalid_file_type():
    files = {"file": ("test.txt", b"content", "text/plain")}
    response = client.post("/upload", files=files)
    assert response.status_code == 400
    assert "Only PDF" in response.json()["detail"]
