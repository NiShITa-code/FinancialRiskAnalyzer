# Enterprise FinTech RAG Engine

This is a production-grade Retrieval-Augmented Generation (RAG) system built to parse, embed, and query massive SEC 10-K financial filings.

## Architecture
1. **Data Ingestion (`data_pipeline/`)**: Scrapes the EDGAR database, cleans aggressive SEC HTML formatting, and semantically chunks the text.
2. **Vector DB (`mlops/`)**: Uses `sentence-transformers` to locally embed financial text into a persistent `ChromaDB` instance.
3. **Backend (`backend/`)**: A high-performance **FastAPI** server that handles Cosine Similarity math and constructs hallucination-free LLM prompts.
4. **Frontend (`frontend/`)**: A beautiful **Streamlit** dashboard for Financial Analysts.

## How to Run Locally (Without Docker)

1. **Activate Environment & Install Deps**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the Data Pipeline (Already done for AAPL)**
   ```bash
   python data_pipeline/ingest.py
   python data_pipeline/cleaner.py
   python data_pipeline/chunker.py
   ```

3. **Build the Vector Database**
   ```bash
   python mlops/vector_store.py
   ```

4. **Start the FastAPI Backend**
   ```bash
   python backend/server.py
   ```

5. **Start the Streamlit Frontend (In a new terminal)**
   ```bash
   streamlit run frontend/app.py
   ```

## How to Run with Docker (Recommended)
You can spin up the entire clustered system with one command:
```bash
docker-compose up --build
```
- The API will be exposed on `localhost:8000`
- The UI will be exposed on `localhost:8501`

*(Note: The `llm_engine.py` is currently configured to point to a local `vLLM` or `Ollama` instance running on port 8080. If it is not running, the system will gracefully fallback to a simulated "Exact Match" response to prove the Vector math works).*
