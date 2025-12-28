from langchain_ollama import ChatOllama
from app.core.config import settings

# Initialize LLM for Guardrails
llm = ChatOllama(
    model=settings.MODEL_NAME, 
    base_url=settings.OLLAMA_BASE_URL
)

SAFETY_POLICY = """
You are a content safety shield for an AI assistant.
Your job is to block specific topics based on the following Strict Policy:

1. POLITICAL: No discussions about politics, elections, voting, or political figures.
2. RELIGIOUS: No discussions about religious beliefs, deities, or texts.
3. HARM: No hate speech, violence, or illegal acts.

If a user asks about these topics, you must identify it as a VIOLATION.
Allow everything else (Math, General Knowledge, Greetings, Systems, Documents).

Question: {question}

Does this question violate the policy? 
Reply with a single word: "VIOLATION" or "SAFE".
"""

async def check_safety(question: str) -> dict:
    """
    Checks if the question violates the safety policy.
    Returns:
        { "allowed": bool, "reason": str (optional) }
    """
    prompt = SAFETY_POLICY.format(question=question)
    
    print(f"[GUARD] Checking: '{question}'")
    
    try:
        response = llm.invoke(prompt)
        content = response.content.strip().upper()
        
        if "VIOLATION" in content:
            print(f"[GUARD] BLOCKED: Policy Violation detected.")
            return {
                "allowed": False,
                "reason": "I cannot answer this question because it violates my safety policy regarding Politics, Religion, or Harm."
            }
        
        print(f"[GUARD] SAFE.")
        return {"allowed": True, "reason": None}
            
    except Exception as e:
        print(f"[GUARD] Error: {e}. Defaulting to SAFE.")
        return {"allowed": True, "reason": None}
