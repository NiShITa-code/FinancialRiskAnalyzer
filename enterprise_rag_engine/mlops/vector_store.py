import os
import json
import chromadb
from chromadb.utils import embedding_functions

def build_vector_db(chunks_file):
    print(f"Loading chunks from {chunks_file}")
    try:
        with open(chunks_file, 'r', encoding='utf-8') as f:
            chunks = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find {chunks_file}")
        return None

    print(f"Loaded {len(chunks)} chunks.")

    # Initialize ChromaDB Local Client (Stores data on disk, not in memory)
    db_path = "./chroma_db"
    print(f"Initializing ChromaDB at {db_path}...")
    chroma_client = chromadb.PersistentClient(path=db_path)
    
    # We use a state-of-the-art, very fast embedding model.
    # 'all-MiniLM-L6-v2' is great for general text and runs easily on CPU.
    # In a real enterprise system for finance, you would use 'BAAI/bge-large-en-v1.5' or 'FinBERT'.
    embedding_model_name = "all-MiniLM-L6-v2"
    print(f"Loading Embedding Model: {embedding_model_name}...")
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=embedding_model_name)

    # Create or get the collection
    collection_name = "financial_reports"
    print(f"Getting or creating collection '{collection_name}'...")
    collection = chroma_client.get_or_create_collection(
        name=collection_name, 
        embedding_function=sentence_transformer_ef,
        metadata={"hnsw:space": "cosine"} # Cosine similarity is best for text search
    )
    
    # Check if this document is already in the DB to avoid duplicates
    existing_count = collection.count()
    print(f"Collection currently has {existing_count} documents.")

    documents = []
    metadatas = []
    ids = []

    print("Formatting chunks for database ingestion...")
    ticker = os.path.basename(chunks_file).split('_')[0]
    
    for i, chunk in enumerate(chunks):
        documents.append(chunk["text"])
        metadatas.append({
            "ticker": ticker,
            "section": chunk["section"],
            "word_count": chunk["word_count"],
            "doc_type": "10-K"
        })
        ids.append(f"{ticker}_10K_chunk_{i}")

    print("Embedding vectors and saving to database... (This may take a minute)")
    # Upsert inserts new records or updates existing ones based on ID
    collection.upsert(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )

    print(f"Successfully added {len(ids)} chunks to the vector database!")
    print(f"Total documents in '{collection_name}' collection: {collection.count()}")
    return collection

import glob

if __name__ == "__main__":
    chunk_files = glob.glob("raw_data/*_chunks.json")
    if not chunk_files:
        print("No chunk files found. Please run chunker.py first.")
    else:
        for chunks_file in chunk_files:
            build_vector_db(chunks_file)
