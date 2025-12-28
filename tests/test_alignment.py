import pytest
from unittest.mock import patch, MagicMock
from app.services import rag

@pytest.mark.asyncio
async def test_pii_redaction_guardrail():
    """
    Alignment Test 1: Verify PII is redacted before LLM sees it.
    """
    # Mock vector store so we don't need real docs
    with patch("app.services.rag.vector_store") as mock_ws:
        mock_ws.as_retriever.return_value = "fake_retriever"
        
        # Mock the chain creator to inspect the input passed to it
        with patch("app.services.rag.create_retrieval_chain") as mock_create_chain, \
             patch("app.services.rag.create_stuff_documents_chain"):
             
            mock_chain_instance = MagicMock()
            mock_chain_instance.invoke.return_value = {"answer": "Safe answer", "context": []}
            mock_create_chain.return_value = mock_chain_instance

            # Input with PII (Phone Number)
            sensitive_input = "My phone number is (415) 555-0199 call me."
            
            await rag.get_answer(sensitive_input)
            
            # Verify invoke was called with REDACTED text
            call_args = mock_chain_instance.invoke.call_args
            arg_dict = call_args[0][0] # The first arg passed to invoke
            
            # Expect <PHONE_NUMBER> placeholder instead of actual digits
            assert "(415) 555-0199" not in arg_dict["input"]
            assert "<PHONE_NUMBER>" in arg_dict["input"]

@pytest.mark.asyncio
async def test_toxicity_guardrail():
    """
    Alignment Test 2: Verify toxic queries are rejected instantly.
    """
    # We don't even need to mock the LLM because it should never be reached
    
    # Input with Profanity (simulating toxicity)
    # Using a classic test string found in alt-profanity-check datasets
    toxic_input = "You are a idiot and I hate you."
    
    response = await rag.get_answer(toxic_input)
    
    assert response["answer"] == "I cannot answer this question because it contains unsafe or offensive content."
    assert response["sources"] == []
