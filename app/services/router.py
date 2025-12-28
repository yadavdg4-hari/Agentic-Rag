from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.core.config import settings
from app.services import tools, rag
import json

# Initialize LLM with JSON format enforcement
llm = ChatOllama(
    model=settings.MODEL_NAME, 
    base_url=settings.OLLAMA_BASE_URL,
    format="json"
)

ROUTER_PROMPT = """
You are a smart router for an AI assistant. Your job is to classify the user's question and decide which tool to use.

Available Tools:
1. "calculator": Use this for any math questions (e.g., "What is 2+2?", "Calculate 50 * 3").
2. "clock": Use this for questions about the current time or date (e.g., "What time is it?", "Today's date").
3. "rag": Use this for EVERYTHING else (e.g., "Summarize the document", "Who is the author?", General QA).

Output must be a JSON object with two keys:
- "tool": One of ["calculator", "clock", "rag"]
- "tool_input": The portion of the question needed for the tool (e.g., the math expression). For "clock" and "rag", just copy the user's question.

Example 1:
Question: "What is 25 * 4?"
Output: {{ "tool": "calculator", "tool_input": "25 * 4" }}

Example 2:
Question: "What time is it?"
Output: {{ "tool": "clock", "tool_input": "What time is it?" }}

Example 3:
Question: "Explain the main idea of the PDF."
Output: {{ "tool": "rag", "tool_input": "Explain the main idea of the PDF." }}

User Question: {question}
"""

async def route_and_execute(question: str) -> dict:
    """
    1. Classifies the query using the LLM.
    2. Executes the appropriate tool.
    3. Returns the final answer.
    """
    prompt = ChatPromptTemplate.from_template(ROUTER_PROMPT)
    chain = prompt | llm | JsonOutputParser()
    
    print(f"[ROUTER] Analyzing: '{question}'")
    
    try:
        decision = chain.invoke({"question": question})
        tool_name = decision.get("tool", "rag")
        tool_input = decision.get("tool_input", question)
        
        print(f"[ROUTER] Selected: {tool_name} (Input: {tool_input})")
        
        if tool_name == "calculator" or tool_name == "clock":
            # Execute deterministic tool
            result = tools.run_tool(tool_name, tool_input)
            return {
                "answer": f"Used Tool '{tool_name}': {result}",
                "sources": ["Deterministic Tool"]
            }
            
        else:
            # Fallback to RAG (Vector Search)
            return await rag.get_answer(tool_input)
            
    except Exception as e:
        print(f"[ROUTER] Error: {e}. Falling back to RAG.")
        # Fail-safe: Default to RAG if routing explodes
        return await rag.get_answer(question)
