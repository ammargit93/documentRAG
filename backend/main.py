import uuid
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
from groq import Groq
import os 

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = PersistentClient(path="db")
collection = client.get_or_create_collection("rag_docs")
embedder = SentenceTransformer("all-MiniLM-L6-v2")
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
from pypdf import PdfReader

@app.post("/ingest")
async def ingest_document(file: UploadFile = File(...)):
    raw = await file.read()
    if file.filename.lower().endswith(".pdf"):
        reader = PdfReader(file.file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
    # else:
    #     text = raw.decode("utf-8", errors="ignore")

    if not text.strip():
        return {"error": "Unable to extract text from document."}

    embedding = embedder.encode(text).tolist()
    doc_id = str(uuid.uuid4())

    collection.add(
        documents=[text],
        embeddings=[embedding],
        ids=[doc_id]
    )

    return {"status": "stored", "filename": file.filename, "id": doc_id}



@app.post("/chat")
async def chat(request: dict):
    query = request["query"]
    q_emb = embedder.encode(query).tolist()
    results = collection.query(
        query_embeddings=[q_emb],
        n_results=2
    )
    documents = results["documents"][0]
    context = "\n\n".join(documents) if documents else "No relevant document found."
    prompt = f"""
    
You are a helpful and neutral RAG assistant. 
Use ONLY the provided context to answer. 
If the context does not provide enough information, respond normally like you would as an LLM.


    CONTEXT:
    {context}

    USER QUESTION:
    {query}

    FINAL ANSWER:"""
    completion = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400,
    )
    
    answer = completion.choices[0].message.content
    return {"answer": answer}
