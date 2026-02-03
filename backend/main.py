from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
from sentence_transformers import SentenceTransformer
import os
try:
    from backend.endee_client import EndeeClient
except ImportError:
    from endee_client import EndeeClient

# Config
INDEX_NAME = "movie_db"
ENDEE_URL = "http://localhost:8080"
MODEL_NAME = "all-MiniLM-L6-v2"

app = FastAPI(title="CineMatch AI")

# Global instances
model: SentenceTransformer = None
client: EndeeClient = None
movies_db = {} # In-memory lookup

# Models
class SearchRequest(BaseModel):
    query: str
    k: Optional[int] = 5

class SearchResult(BaseModel):
    id: str
    score: float
    title: str
    plot: str
    genre: str
    rating: str

@app.on_event("startup")
def startup_event():
    global model, client, movies_db
    print("Initializing model...")
    model = SentenceTransformer(MODEL_NAME)
    print("Initializing Endee client...")
    client = EndeeClient(base_url=ENDEE_URL)
    
    # Load movies into memory for fast lookup by ID
    import json
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(base_dir, "../data/movies.json")
    if os.path.exists(data_file):
        with open(data_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            for m in data:
                movies_db[m['id']] = m

@app.get("/api/health")
def health_check():
    endee_status = client.is_alive()
    return {"status": "ok", "endee_connected": endee_status}

@app.post("/api/search", response_model=List[SearchResult])
def search(req: SearchRequest):
    if not client.is_alive():
        raise HTTPException(status_code=503, detail="Endee database is not reachable")

    # 1. Embed Query
    query_vector = model.encode(req.query).tolist()

    # 2. Search Endee
    try:
        results = client.search(INDEX_NAME, query_vector, k=req.k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 3. Process Results
    output = []
    
    if isinstance(results, list):
         for item in results:
             doc_id = "unknown"
             score = 0.0
             
             if isinstance(item, dict):
                 doc_id = item.get('id', 'unknown')
                 score = item.get('distance', 0.0)
             elif isinstance(item, (list, tuple)) and len(item) >= 2:
                 # Endee returns [score, id, ...]
                 score = float(item[0])
                 doc_id = str(item[1])
             
             # Fetch movie details
             movie = movies_db.get(doc_id)
             if movie:
                 output.append(SearchResult(
                     id=doc_id, 
                     score=score, 
                     title=movie.get('title') or "Unknown",
                     plot=movie.get('plot') or "No description",
                     genre=movie.get('genre') or "Unknown",
                     rating=str(movie.get('rating') or "N/A")
                 ))
             
    return output

# Mount static files for frontend
# Ensure frontend dir exists relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")

if not os.path.exists(FRONTEND_DIR):
    os.makedirs(FRONTEND_DIR)

app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="static")
