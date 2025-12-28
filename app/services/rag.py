from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from app.core.config import settings
from app.services.security import validate_input, sanitize_input

# Global vector store instance
vector_store = None
embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url=settings.OLLAMA_BASE_URL)

async def add_documents_to_index(documents: list[Document]):
    """
    Adds documents to the global FAISS vector store.
    Create a new index if one doesn't exist.
    """
    global vector_store
    
    if not documents:
        return
        
    if vector_store is None:
        vector_store = FAISS.from_documents(documents, embeddings)
    else:
        # FAISS add_documents is synchronous, but fast enough for small docs
        # In prod, this should be offloaded to a worker
        vector_store.add_documents(documents)

async def get_answer(question: str) -> dict:
    """
    Retrieves relevant documents and generates an answer using GPT.
    Enforces Security Guardrails (Toxicity Check & PII Redaction).
    """
    global vector_store
    
    # 1. Guardrail: Toxicity Check
    if not validate_input(question):
        return {
            "answer": "I cannot answer this question because it contains unsafe or offensive content.",
            "sources": []
        }
        
    # 2. Compliance: PII Redaction
    clean_question = sanitize_input(question)
    
    if vector_store is None:
        return {"answer": "No documents uploaded yet. Please upload a PDF first.", "sources": []}
        
    llm = ChatOllama(
        model=settings.MODEL_NAME, 
        base_url=settings.OLLAMA_BASE_URL
    )
    
    prompt = ChatPromptTemplate.from_template("""
    Answer the following question based only on the provided context:
    
    <context>
    {context}
    </context>
    
    Question: {input}
    """)
    
    # Use the SANITIZED question for retrieval and generation
    print(f"🔍 [DEBUG] Retrieving docs for: '{clean_question}'")
    
    # Run retrieval manually first to debug
    retriever = vector_store.as_retriever()
    retrieved_docs = retriever.invoke(clean_question)
    
    print(f"📄 [DEBUG] Found {len(retrieved_docs)} chunks.")
    for i, doc in enumerate(retrieved_docs):
        print(f"   --- Chunk {i+1} ---")
        print(doc.page_content[:150] + "...") # Print first 150 chars
        print("   -----------------")

    document_chain = create_stuff_documents_chain(llm, prompt)
    retrieval_chain = create_retrieval_chain(retriever, document_chain)
    
    response = retrieval_chain.invoke({"input": clean_question})
    
    # Extract sources and deduplicate
    context_docs = response.get("context", [])
    sources = list(set([doc.metadata.get("source", "unknown") for doc in context_docs]))
    
    return {
        "answer": response["answer"],
        "sources": sources
    }
