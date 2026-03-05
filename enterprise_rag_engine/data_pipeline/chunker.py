import os
import re
import json

def chunk_sec_text(file_path):
    print(f"Reading cleaned file: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return None

    # SEC 10-K filings are famously demarcated by "ITEM X." or "Item X."
    # We will split the massive document roughly into these major sections.
    # A true enterprise solution uses NLP to find semantic boundaries, but Regex works well for SEC.
    
    print("Splitting text by SEC Item headers...")
    
    # Regex to find "ITEM 1.", "Item 1A.", "ITEM 7.", etc.
    # The lookahead prevents capturing the actual text in the split, just the boundary.
    pattern = r'(?=\n(?:ITEM|Item)\s+[1-9][A-Z]?\.)'
    
    sections = re.split(pattern, text)
    
    chunks = []
    current_item = "Unknown Section"
    
    print("Processing chunks...")
    for idx, section in enumerate(sections):
        section = section.strip()
        if not section:
            continue
            
        # Try to identify which Item this is
        match = re.match(r'^(?:ITEM|Item)\s+([1-9][A-Z]?)\.', section)
        if match:
            current_item = f"Item {match.group(1)}"
            
        # If a section is still too large (e.g. Item 7: MD&A is usually 50 pages), 
        # we need to sub-chunk it by paragraphs or a character limit to fit into an embedding model.
        # Most embedding models accept ~512 tokens (roughly 2000 characters).
        
        max_chunk_size = 2000
        paragraphs = section.split('\n\n')
        
        current_chunk_text = ""
        for p in paragraphs:
            if len(current_chunk_text) + len(p) < max_chunk_size:
                current_chunk_text += p + "\n\n"
            else:
                # Save the current chunk
                if current_chunk_text.strip():
                    chunks.append({
                        "section": current_item,
                        "text": current_chunk_text.strip(),
                        "word_count": len(current_chunk_text.split())
                    })
                # Start a new chunk
                current_chunk_text = p + "\n\n"
                
        # Append the last trailing chunk
        if current_chunk_text.strip():
            chunks.append({
                "section": current_item,
                "text": current_chunk_text.strip(),
                "word_count": len(current_chunk_text.split())
            })
            
    print(f"Created {len(chunks)} chunks.")
    
    # Save as JSON for easy loading into the Vector DB later
    out_path = file_path.replace('_clean.txt', '_chunks.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, indent=4)
        
    print(f"Chunks saved to {out_path}")
    return chunks

import glob

if __name__ == "__main__":
    clean_files = glob.glob("raw_data/*_clean.txt")
    if not clean_files:
        print("No cleaned texts found. Please run cleaner.py first.")
    else:
        for clean_file in clean_files:
            chunk_sec_text(clean_file)
