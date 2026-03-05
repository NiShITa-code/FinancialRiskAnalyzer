import chromadb
from chromadb.utils import embedding_functions

# Initialize the globally reused objects
db_path = "./chroma_db"
collection_name = "financial_reports"
embedding_model_name = "all-MiniLM-L6-v2"

print(f"Loading ChromaDB from {db_path}...")
chroma_client = chromadb.PersistentClient(path=db_path)
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=embedding_model_name)

try:
    collection = chroma_client.get_collection(
        name=collection_name,
        embedding_function=sentence_transformer_ef
    )
    print(f"Successfully loaded collection with {collection.count()} documents.")
except Exception as e:
    print(f"Error loading collection: {e}. Please ensure you ran vector_store.py")
    collection = None

def retrieve_context(query_text: str, n_results: int = 3, ticker: str = None) -> list:
    """
    Takes a user query, converts it to a vector, and searches the Chroma database
    for the top `n_results` most relevant chunks.
    Optionally filters by ticker (e.g., 'AAPL').
    """
    if not collection:
        return [{"error": "Database not initialized"}]

    print(f"Querying database for: '{query_text}'")
    
    where_clause = None
    if ticker:
        where_clause = {"ticker": ticker.upper()}

    # Query the collection
    results = collection.query(
        query_texts=[query_text],
        n_results=n_results,
        where=where_clause
    )

    documents = results['documents'][0]
    metadatas = results['metadatas'][0]
    distances = results['distances'][0]

    retrieved_chunks = []
    
    for doc, meta, dist in zip(documents, metadatas, distances):
        chunk_info = {
            "text": doc,
            "section": meta.get("section", "Unknown"),
            "ticker": meta.get("ticker", "Unknown"),
            "doc_type": meta.get("doc_type", "Unknown"),
            # In cosine similarity space mapped by Chroma (L2 equivalent usually), lower is closer
            "distance_score": round(dist, 4) 
        }
        retrieved_chunks.append(chunk_info)

    return retrieved_chunks

# For quick local testing without the server
if __name__ == "__main__":
    test_query = "What are the primary geopolitical and supply chain risks?"
    print("\n--- Running Test Query ---")
    results = retrieve_context(test_query, n_results=2)
    
    for i, res in enumerate(results):
        print(f"\n[Result {i+1}] Score: {res['distance_score']} | Source: {res['ticker']} {res['doc_type']} ({res['section']})")
        # Print a snippet of the text
        print(f"Preview: {res['text'][:200]}...")
