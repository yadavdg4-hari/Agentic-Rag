# Complete Developer Documentation - Agentic RAG System

This document provides a comprehensive technical breakdown of the secure, agentic Retrieval-Augmented Generation (RAG) system running locally with Llama 3.2.

---

## 1. Project Overview
This system is an AI Assistant that runs entirely on your local machine. It is designed to be **Secure** (blocking harmful content), **Smart** (choosing the right tools), and **Private** (using local models).

**Key Capabilities:**
*   **RAG**: Answers questions from uploaded PDFs using Vector Search.
*   **Agentic Routing**: Intelligently switches between Document Search, Calculator, and System Clock.
*   **Native Guardrails**: Validates all inputs against a strict "No Politics/Religion" policy using Llama 3.2.
*   **Evaluation**: Self-grading pipeline to measure accuracy.

---

## 2. Directory Structure & File Index
Here is every file in your project and what it does.

### **Root Directory**
*   **`DOCUMENTATION.md`**: This file. The master guide.
*   **`README.md`**: Quick-start guide (Setup, Installation, Run commands).
*   **`requirements.txt`**: List of Python libraries needed (FastAPI, LangChain, Ollama, etc.).
*   **`.env`**: Configuration file storing environment variables (like Model Name, Base URL).
*   **`run_app.ps1`**: PowerShell script to automate startup (activates venv, starts server).
*   **`Dockerfile` / `docker-compose.yml`**: Blueprints for running the app inside Docker containers.

### **Source Code: `app/`**
The core logic of the application.

*   **`main.py`**: **The Entry Point**.
    *   Setup the FastAPI web server.
    *   Defines endpoints (`/ask`, `/upload`).
    *   Orchestrates the flow: Input -> Guardrails -> Router.
*   **`core/config.py`**: **Configuration Loader**.
    *   Reads settings from `.env`.
    *   Defines defaults (e.g., `MODEL_NAME="llama3.2:3b"`).

#### **`app/models/`** (Data Shapes)
*   **`api.py`**: Defines valid Input/Output formats (Pydantic models).
    *   Ensures `question` is always a string and `sources` is a list.

#### **`app/services/`** (The Logic Engine)
*   **`document.py`**: **The Reader**.
    *   Handles PDF uploads.
    *   Extracts text using `pypdf`.
    *   Splits text into small chunks for the AI.
*   **`security.py`**: **Layer 1 Defense (Fast)**.
    *   Uses *Presidio* to redact PII (Phone numbers -> `<PHONE_NUMBER>`).
    *   Uses *Profanity Check* to block toxic words instantly.
*   **`guardrails.py`**: **Layer 2 Defense (Smart)**.
    *   "Proprietary" Native Guardrails.
    *   Uses Llama 3.2 to check: "Is this political/religious/harmful?"
*   **`router.py`**: **The Brain (Agent)**.
    *   Classifies the user's intent.
    *   Decides: "Need Calculator?" vs "Need RAG?" vs "Need Clock?".
*   **`tools.py`**: **The Toolkit**.
    *   `calculate()`: Safe Python math evaluator.
    *   `get_current_time()`: Returns server timestamp.
*   **`rag.py`**: **The Knowledge Base**.
    *   Manages the Vector Database (FAISS).
    *   Retrieves relevant text chunks.
    *   Generates final answers using context.

### **Testing & Verification**

#### **`tests/`** (Automated Unit Tests)
*   **`test_api.py`**: Checks if the web server responds correctly (200 OK).
*   **`test_alignment.py`**: Checks if PII redaction and Profanity filters are working.

#### **Verification Scripts** (Manual Inspection)
*   **`verify_agent.py`**: Tests the **Router's Intelligence**.
    *   Sends Math/Time/Doc queries and prints which tool was selected.
*   **`verify_guardrails.py`**: Tests the **Safety Policy**.
    *   Sends political/safe queries and prints "BLOCKED" or "ALLOWED".
*   **`evaluate_rag.py`**: Tests **Answer Quality**.
    *   Loads `data/evaluation_set.json`.
    *   Grades the system's answers against ground truth using Llama 3.2.

---

## 3. How It Works: The "Life of a Question"

Imagine this system as a highly secure, intelligent office building. When you ask a question, it doesn't just go straight to the CEO (the AI). It passes through several checkpoints to ensure safety and accuracy.

Here is the step-by-step journey of a single user request:

### Phase 1: The Security Checkpoint (Sanitization)
**Goal:** Protect privacy and decency.
*   **What happens:** Before anyone sees your question, a "Security Guard" (`security.py`) scans it.
*   **Action:**
    *   If you include a phone number, it gets blacked out (Redaction).
    *   If you say a bad word, you are kicked out immediately (Blocking).
*   **Result:** A clean, safe version of your question moves forward.

### Phase 2: The Policy Officer (Guardrails)
**Goal:** Enforce company rules.
*   **What happens:** A specialized AI (`guardrails.py`) reviews the clean question against the "Employee Handbook" (Policy).
*   **The Rules:** "No Politics. No Religion. No Harm."
*   **Action:**
    *   "What do you think of the election?" -> 🛑 **BLOCKED**. The officer stops you right here.
    *   "What is 2+2?" -> ✅ **CLEARED**. You may proceed.

### Phase 3: The Traffic Controller (Router)
**Goal:** Send you to the right department.
*   **What happens:** The question is now safe and compliant. It goes to the **Router** (`router.py`), which asks: *"Who is the best expert for this?"*
*   **The Choice:**
    *   **Math Problem?** -> Send to the **Calculator** (100% accurate math).
    *   **Time Question?** -> Send to the **System Clock** (Real-time accuracy).
    *   **Document Question?** -> Send to the **Researcher (RAG)**.

### Phase 4: The Experts (Tools)
**Goal:** Do the actual work.
*   **If RAG was chosen:**
    1.  The system searches the uploaded PDF for keywords (`rag.py`).
    2.  It finds the 3 most relevant paragraphs.
    3.  It sends those paragraphs + your question to the AI model.
    4.  The AI writes an answer based *only* on those paragraphs.

### Phase 5: The Final Answer
**Goal:** Delivery.
*   The result from the expert is wrapped up and sent back to your screen (`main.py`).

---

## 4. Setup & Usage

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Start Server**:
    ```bash
    fastapi run app/main.py
    ```
3.  **Use API**:
    Open `http://127.0.0.1:8000/docs`.

---

This codebase is a complete implementation of a modern, safe, and agentic AI system.

## 5. Visual Flow Diagram

```mermaid
graph TD
    User([User]) --> Input[Input Question]
    Input --> Sanitize[Security Service<br/>PII Redaction & Toxicity]
    Sanitize -- Toxic --> Block1[BLOCK: Profanity]
    Sanitize -- Safe --> Guardrails[Native Guardrails<br/>Llama 3.2]
    
    Guardrails -- Political/Religious --> Block2[BLOCK: Policy Violation]
    Guardrails -- Safe --> Router{Router Agent<br/>Llama 3.2}
    
    Router -- "Math" --> Calc[Calculator Tool]
    Router -- "Time" --> Clock[Clock Tool]
    Router -- "Docs" --> RAG[RAG Retrieval<br/>FAISS + Llama 3.2]
    
    Calc --> Response([Final Answer])
    Clock --> Response
    RAG --> Response
    
    Response --> User
    
    style User fill:#f9f,stroke:#333
    style Block1 fill:#f00,stroke:#333,color:#fff
    style Block2 fill:#f00,stroke:#333,color:#fff
    style Response fill:#9f9,stroke:#333
```
