# RAG + LLaMA Chat Application

A modern chat interface powered by **retrieval-augmented generation (RAG)** using **ChromaDB** for document storage and **Groq LLaMA-3.3-70B-Versatile** for natural language responses.

---

## Architecture & Approach

### 1. Frontend
- Built with **React**.
- Features:
  - Chat interface with **text input**, **file upload**, and **send button**.
  - Supports sending messages and uploading documents (PDF/DOCX/TXT).
  - Displays messages in a modern, clean chat bubble layout.
  - Shows attachments with file icons.

### 2. Backend
- Built with **FastAPI**.
- Components:
  1. **Document Ingestion**
     - Accepts uploaded files via `/ingest`.
     - Extracts text depending on file type:
       - PDF → `PyPDF`
       - DOCX → `python-docx`
       - TXT → plain decoding
     - Optionally chunks large documents for better retrieval.
     - Embeds documents using `SentenceTransformer` (`all-MiniLM-L6-v2`) and stores them in **ChromaDB**.
  2. **Chat / RAG**
     - Accepts user queries via `/chat`.
     - Embeds query and retrieves the **most relevant document chunks** from ChromaDB.
     - Constructs a **prompt for Groq LLaMA-3.3-70B-Versatile**:
       - Includes retrieved context.
       - Instructs the model to **answer neutrally** if information is insufficient.
     - Returns model’s response to the frontend.

### 3. RAG Prompt Design
- Ensures the LLM:
  - Uses only retrieved context.
  - Provides neutral responses when context is missing.
  - Avoids hallucinations and unnecessary speculation.

