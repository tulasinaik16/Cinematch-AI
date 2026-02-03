import os
import time
import requests
import pandas as pd
import json
from sentence_transformers import SentenceTransformer
from endee_client import EndeeClient

# Configuration
INDEX_NAME = "movie_db"
# Resolve data file relative to this script's location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "../data/movies.json")
ENDEE_URL = "http://localhost:8080"
MODEL_NAME = "all-MiniLM-L6-v2" # Small model for speed

def download_dataset():
    print("Downloading TMDB 5000 dataset (Best Quality)...")
    try:
        # Verified working URL for tmdb_5000_movies.csv
        url = "https://raw.githubusercontent.com/rengalv/Movies-Data-Analysis-Grab-a-Popcorn/master/tmdb_5000_movies.csv"
        df = pd.read_csv(url)
        
        processed = []
        for i, row in df.iterrows():
            # Parse Genres (stored as JSON string)
            # e.g. [{"id": 28, "name": "Action"}, ...]
            try:
                genres_list = json.loads(row.get('genres', '[]'))
                genre_str = ", ".join([g['name'] for g in genres_list])
            except:
                genre_str = "General"

            # Skip invalid
            if pd.isna(row.get('overview')) or pd.isna(row.get('title')):
                continue

            processed.append({
                "id": str(i),
                "title": row.get('title', 'Unknown'),
                "plot": row.get('overview', 'No description.'),
                "genre": genre_str,
                "rating": str(row.get('vote_average', 'N/A'))
            })
            
        # Return top 1000 for quality/speed balance
        return processed[:1000]
    except Exception as e:
        print(f"Error downloading TMDB data: {e}")
        return []

def ingest():
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)
    
    print("Connecting to Endee...")
    client = EndeeClient(base_url=ENDEE_URL)
    
    if not client.is_alive():
        print(f"Warning: Could not connect to Endee at {ENDEE_URL}. Is it running?")
    
    # Create Index
    print(f"Creating index '{INDEX_NAME}'...")
    try:
        client.create_index(INDEX_NAME, dim=384, space_type="cosine", quant_level="float32")
    except Exception as e:
        print(f"Index creation note: {e}")

    # GET DATA
    try:
        movies = download_dataset()
        # Save locally for the backend to read later
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(movies, f, indent=2)
    except Exception as e:
        print(f"Failed to download/save data: {e}")
        return

    print(f"Processing {len(movies)} movies...")

    # Embed and Insert (Batching for speed)
    batch_size = 50
    for i in range(0, len(movies), batch_size):
        batch = movies[i:i+batch_size]
        print(f"Embedding batch {i} to {i+len(batch)}...")
        
        texts = [f"{m['title']} {m['genre']} {m['plot']}" for m in batch]
        embeddings = model.encode(texts)
        
        vectors = []
        for mv, emb in zip(batch, embeddings):
            vectors.append({
                "id": mv['id'],
                "vector": emb.tolist(),
                "sparse_indices": [],
                "sparse_values": []
            })
            
        client.insert_vectors(INDEX_NAME, vectors)

    print("Ingestion complete!")

if __name__ == "__main__":
    ingest()
