# CineMatch AI: Semantic Movie Search

A high-performance Movie Recommendation Engine powered by **Endee Vector Database** and **Sentence Transformers**. 
Unlike traditional keyword search, CineMatch AI understands the *semantics* of your query. You can search for "movies about time travel paradoxes" or "sad story in space" and get accurate results.

## 🚀 Features
- **Semantic Search**: Powered by `all-MiniLM-L6-v2` embeddings.
- **Real-Time Vector DB**: Uses Endee (C++) for blazing fast similarity search.
- **Rich Dataset**: Ingests `TMDB 5000 Movies` with Plots, Ratings, and Genres.
- **Modern UI**: Clean, dark-mode web interface with live search and similarity scores.

## 🛠️ Prerequisites
- **Python 3.8+**
- **Endee Vector Database** (Must be running locally)
  - This project communicates with Endee via REST API.
  - [Endee Repository & Setup Instructions](https://github.com/endee-org/endee)

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/cinematch-ai.git
   cd cinematch-ai
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## ⚡ Quick Start

### 1. Start Endee Server
Ensure your Endee instance is running on `http://localhost:8080`.

### 2. Ingest Data
Download the dataset and populate the vector database:
```bash
python backend/ingest.py
```
*This downloads the TMDB 5000 dataset, generates embeddings, and inserts them into Endee.*

### 3. Run the App
Start the FastAPI backend (serves both API and Frontend):
```bash
uvicorn backend.main:app --reload
```

### 4. Explore
Open your browser to:
👉 **http://localhost:8000**

## 📂 Project Structure
```
.
├── backend/
│   ├── main.py          # FastAPI Server & Search Logic
│   ├── ingest.py        # Data Ingestion & Embedding Pipeline
│   └── endee_client.py  # Python Client for Endee API
├── frontend/
│   ├── index.html       # Search UI
│   ├── style.css        # Styling & Animations
│   └── app.js           # Frontend Logic & State Management
├── data/                # Generated data files (gitignored)
└── requirements.txt     # Python Dependencies
```

## 🔧 implementation Details
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` (384 Dimensions).
- **Backend Framework**: FastAPI (High performance async Python).
- **Frontend**: Vanilla JS + HTML5 (No build step required).
