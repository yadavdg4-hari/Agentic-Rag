from fastapi import UploadFile
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import io
import pypdf

async def process_pdf(file: UploadFile) -> list[Document]:
    """
    Reads a PDF file upload, extracts text, and splits it into chunks.
    """
    # Read file content
    content = await file.read()
    file_like = io.BytesIO(content)
    
    # Parse PDF
    pdf_reader = pypdf.PdfReader(file_like)
    text = ""
    for page in pdf_reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
        
    # Create Document object (we treat the whole PDF as one doc initially, then split)
    doc = Document(page_content=text, metadata={"source": file.filename})
    
    # Split text
    # chunk_size=1000 chars is a reasonable default for RAG
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents([doc])
    
    return chunks
