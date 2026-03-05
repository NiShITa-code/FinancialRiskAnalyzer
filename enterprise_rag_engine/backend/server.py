from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

# Import our custom retrieval module
try:
    from backend.retrieval import retrieve_context
except ImportError:
    from retrieval import retrieve_context

app = FastAPI(
    title="Enterprise RAG Engine: Financial Risk Analyzer",
    description="Backend API for querying SEC 10-K RAG database",
    version="1.0.0"
)

# Pydantic models for API request/response validation
class QueryRequest(BaseModel):
    query: str
    ticker: Optional[str] = None
    n_results: int = 3

class SourceChunk(BaseModel):
    text: str
    section: str
    ticker: str
    doc_type: str
    distance_score: float

class QueryResponse(BaseModel):
    query: str
    sources_retrieved: int
    context: List[SourceChunk]

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Enterprise Financial RAG API is running."}

@app.post("/api/v1/retrieve", response_model=QueryResponse)
def retrieve_documents(request: QueryRequest):
    """
    Core RAG retrieval endpoint. 
    Accepts a user question, searches the Vector DB, and returns the most relevant raw SEC text.
    """
    try:
        results = retrieve_context(
            query_text=request.query, 
            n_results=request.n_results, 
            ticker=request.ticker
        )
        
        if len(results) > 0 and "error" in results[0]:
            raise HTTPException(status_code=500, detail=results[0]["error"])
            
        return QueryResponse(
            query=request.query,
            sources_retrieved=len(results),
            context=results
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

import os
from data_pipeline.ingest import get_sec_data
from data_pipeline.cleaner import clean_sec_html
from data_pipeline.chunker import chunk_sec_text
from mlops.vector_store import build_vector_db

class IngestRequest(BaseModel):
    ticker: str

class IngestResponse(BaseModel):
    ticker: str
    status: str
    chunks_created: int
    message: str

@app.post("/api/v1/ingest", response_model=IngestResponse)
def ingest_ticker_data(request: IngestRequest):
    """
    Dynamically fetches, cleans, chunks, and indexes a company's latest 10-K from the SEC.
    """
    ticker = request.ticker.upper()
    try:
        # 1. Download raw HTML
        print(f"Starting ingestion pipeline for {ticker}...")
        raw_file_path = get_sec_data(ticker)
        if not raw_file_path:
            raise HTTPException(status_code=404, detail=f"Could not find or download 10-K for {ticker}")

        # 2. Clean HTML to text
        print(f"Cleaning {raw_file_path} for {ticker}...")
        clean_sec_html(raw_file_path)
        clean_file_path = raw_file_path.replace('_raw.html', '_clean.txt')

        # 3. Chunk text into semantic sections
        print(f"Chunking {clean_file_path} for {ticker}...")
        chunks = chunk_sec_text(clean_file_path)
        if not chunks:
            raise HTTPException(status_code=500, detail="Failed to chunk the cleaned text.")
            
        chunks_file_path = raw_file_path.replace('_raw.html', '_chunks.json')

        # 4. Build/Update Vector DB
        print(f"Indexing chunks for {ticker} into ChromaDB...")
        build_vector_db(chunks_file_path)

        return IngestResponse(
            ticker=ticker,
            status="success",
            chunks_created=len(chunks),
            message=f"Successfully downloaded, processed, and indexed SEC 10-K for {ticker}."
        )
    except Exception as e:
        print(f"Ingestion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

try:
    from backend.llm_engine import generate_risk_report, generate_advanced_analysis
except ImportError:
    from llm_engine import generate_risk_report, generate_advanced_analysis

class RiskFactor(BaseModel):
    category: str
    severity: str
    quantitative_score: int
    summary: str

class AnalysisResponse(BaseModel):
    ticker: str
    risk_factors: List[RiskFactor]
    strategic_initiatives: List[str]
    executive_summary: str

class AnalyzeRequest(BaseModel):
    ticker: str

def _run_internal_analysis(ticker: str) -> AnalysisResponse:
    """Helper function to run the analysis logic so it can be reused by multiple endpoints."""
    queries = {
        "supply_chain": "supply chain disruptions manufacturing logistics components",
        "regulatory": "regulatory changes lawsuits antitrust compliance laws",
        "cybersecurity": "cybersecurity data breaches hacking privacy",
        "macroeconomic": "inflation interest rates currency exchange macroeconomic",
        "strategic": "strategic growth initiatives new markets R&D innovation strategy"
    }
    
    analysis_contexts = {}
    for category, q in queries.items():
        chunks = retrieve_context(query_text=q, n_results=2, ticker=ticker)
        if len(chunks) > 0 and "error" in chunks[0]:
            raise HTTPException(status_code=500, detail=chunks[0]["error"])
        analysis_contexts[category] = [c for c in chunks if c.get("text")]

    analysis_json = generate_advanced_analysis(ticker, analysis_contexts)

    return AnalysisResponse(
        ticker=ticker,
        risk_factors=[RiskFactor(**rf) for rf in analysis_json.get("risk_factors", [])],
        strategic_initiatives=analysis_json.get("strategic_initiatives", []),
        executive_summary=analysis_json.get("executive_summary", "")
    )

@app.post("/api/v1/analyze", response_model=AnalysisResponse)
def analyze_company(request: AnalyzeRequest):
    """
    Advanced Analyst Workflow: Queries the DB for specific crucial topics
    and synthesizes a structured JSON intelligence report.
    """
    try:
        return _run_internal_analysis(request.ticker.upper())
    except Exception as e:
        print(f"Analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

class CompareRequest(BaseModel):
    tickers: List[str]

class CompareResponse(BaseModel):
    comparisons: List[AnalysisResponse]

@app.post("/api/v1/compare", response_model=CompareResponse)
def compare_companies(request: CompareRequest):
    """
    Competitor Benchmarking Workflow: Runs the advanced analysis pipeline
    in parallel across multiple tickers to generate a comparative matrix.
    """
    results = []
    for ticker in request.tickers:
        ticker = ticker.upper()
        try:
            print(f"Running automated analysis for competitor: {ticker}")
            analysis = _run_internal_analysis(ticker)
            results.append(analysis)
        except Exception as e:
            print(f"Skipping {ticker} due to error: {e}")
            # In a real app we might return partial successes; here we just skip failed ones
            continue
            
    if not results:
        raise HTTPException(status_code=404, detail="Could not analyze any of the requested tickers. Ensure they are ingested.")
        
    return CompareResponse(comparisons=results)

# Placeholder for LLM generation endpoint (Next step)
class GenerationRequest(BaseModel):
    query: str
    ticker: Optional[str] = None
    n_results: int = 3

class GenerationResponse(BaseModel):
    query: str
    report: str

@app.post("/api/v1/generate", response_model=GenerationResponse)
def generate_analysis(request: GenerationRequest):
    """
    Calls /retrieve internally, constructs the hardcore system prompt,
    and sends it to the local LLM to generate the final Risk Report based strictly on context.
    """
    try:
        # 1. Retrieve the mathematically relevant chunks
        results = retrieve_context(
            query_text=request.query, 
            n_results=request.n_results, 
            ticker=request.ticker
        )
        
        if len(results) > 0 and "error" in results[0]:
            raise HTTPException(status_code=500, detail=results[0]["error"])
            
        # 2. Pass context to LLM for final generation
        report = generate_risk_report(request.query, results)
        
        return GenerationResponse(
            query=request.query,
            report=report
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("Starting FastAPI Backend Server on port 8000...")
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
